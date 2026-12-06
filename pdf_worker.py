"""One resource-limited local PDF extraction. This process never loads Flask."""

import base64
from dataclasses import asdict
import json
from pathlib import Path
import sys


MIB = 1024 * 1024
MAX_PDF_BYTES = 500 * MIB
MAX_RESULT_BYTES = 2 * MIB
WORKER_MEMORY_BYTES = 768 * MIB
WORKER_CPU_SECONDS = 8
WORKER_WALL_SECONDS = 15
EXIT_LIMIT_SETUP = 3
EXIT_RESOURCE_LIMIT = 4


def _windows_limits(memory_bytes, cpu_seconds):
    import ctypes as c
    from ctypes import wintypes as w

    class BasicLimit(c.Structure):
        _fields_ = [("process_time", c.c_int64), ("job_time", c.c_int64), ("flags", w.DWORD),
                    ("working_set_min", c.c_size_t), ("working_set_max", c.c_size_t),
                    ("active_processes", w.DWORD), ("affinity", c.c_size_t),
                    ("priority", w.DWORD), ("scheduling", w.DWORD)]

    class ExtendedLimit(c.Structure):
        _fields_ = [("basic", BasicLimit), ("io_counters", c.c_uint64 * 6),
                    ("process_memory", c.c_size_t), ("job_memory", c.c_size_t),
                    ("peak_process_memory", c.c_size_t), ("peak_job_memory", c.c_size_t)]

    kernel = c.WinDLL("kernel32", use_last_error=True)
    create_job = kernel.CreateJobObjectW
    create_job.argtypes, create_job.restype = (c.c_void_p, w.LPCWSTR), w.HANDLE
    set_limits = kernel.SetInformationJobObject
    set_limits.argtypes, set_limits.restype = (w.HANDLE, c.c_int, c.c_void_p, w.DWORD), w.BOOL
    assign = kernel.AssignProcessToJobObject
    assign.argtypes, assign.restype = (w.HANDLE, w.HANDLE), w.BOOL
    current = kernel.GetCurrentProcess
    current.argtypes, current.restype = (), w.HANDLE
    close = kernel.CloseHandle
    close.argtypes, close.restype = (w.HANDLE,), w.BOOL

    job = create_job(None, None)
    if not job:
        raise OSError("PDF job could not be created")
    try:
        limits = ExtendedLimit()
        # JOB_OBJECT_LIMIT_PROCESS_TIME, ACTIVE_PROCESS and PROCESS_MEMORY.
        limits.basic.flags = 0x00000002 | 0x00000008 | 0x00000100
        limits.basic.process_time = cpu_seconds * 10_000_000
        limits.basic.active_processes = 1
        limits.process_memory = memory_bytes
        if not set_limits(job, 9, c.byref(limits), c.sizeof(limits)) or not assign(job, current()):
            raise OSError("PDF job limits could not be applied")
    finally:
        close(job)


def apply_worker_limits(memory_bytes=WORKER_MEMORY_BYTES, cpu_seconds=WORKER_CPU_SECONDS):
    if sys.platform == "win32":
        _windows_limits(memory_bytes, cpu_seconds)
    elif sys.platform.startswith("linux"):
        import resource
        import signal

        for kind, ceiling in ((resource.RLIMIT_AS, memory_bytes), (resource.RLIMIT_CPU, cpu_seconds),
                              (resource.RLIMIT_FSIZE, MAX_RESULT_BYTES), (resource.RLIMIT_CORE, 0)):
            soft, hard = resource.getrlimit(kind)
            # Keep any stricter limit inherited from the service or host.
            cap = min(value for value in (soft, hard, ceiling) if value != resource.RLIM_INFINITY)
            resource.setrlimit(kind, (cap, cap))
        signal.alarm(WORKER_WALL_SECONDS + 2)
    else:
        raise OSError("PDF worker resource limits are unavailable on this platform")


def _deny_network_and_processes(event, _args):
    if event.startswith(("socket.", "subprocess.")) or event in {"os.system", "os.exec", "os.posix_spawn", "os.fork"}:
        raise PermissionError("PDF extraction has no network or subprocess access")


def main():
    try:
        apply_worker_limits()
    except (OSError, ValueError):
        return EXIT_LIMIT_SETUP
    sys.addaudithook(_deny_network_and_processes)
    # -I excludes the working directory. Load the analyzer from this checkout only.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from document_intelligence import PDFAnalysisError, _parse_pdf

    try:
        settings = json.loads(sys.stdin.buffer.read(8192))
        try:
            report = asdict(_parse_pdf(Path(sys.argv[1]), **settings))
            if report["cover_bytes"] is not None:
                report["cover_bytes"] = base64.b64encode(report["cover_bytes"]).decode("ascii")
            output = {"analysis": report}
        except PDFAnalysisError as error:
            output = {"message": str(error), "status": error.status}
        encoded = json.dumps(output, ensure_ascii=False).encode("utf-8")
        if len(encoded) > MAX_RESULT_BYTES:
            return EXIT_RESOURCE_LIMIT
        with Path(sys.argv[2]).open("xb") as result:
            result.write(encoded)
    except MemoryError:
        return EXIT_RESOURCE_LIMIT
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
