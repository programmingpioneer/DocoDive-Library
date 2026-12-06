"""Canonical authored curricula for subjects that previously had placeholder pages."""
from .devops import TRACK as DEVOPS
from .mathematics import TRACK as MATHEMATICS
from .functional_programming import TRACK as FUNCTIONAL_PROGRAMMING
from .embedded_systems import TRACK as EMBEDDED_SYSTEMS
from .operating_systems import TRACK as OPERATING_SYSTEMS
from .software_architecture import TRACK as SOFTWARE_ARCHITECTURE
from .theoretical_cs import TRACK as THEORETICAL_CS
from .others import TRACK as OTHERS

CATALOG = {
    'devops': DEVOPS,
    'mathematics': MATHEMATICS,
    'functional-programming': FUNCTIONAL_PROGRAMMING,
    'embedded-systems': EMBEDDED_SYSTEMS,
    'operating-systems': OPERATING_SYSTEMS,
    'software-architecture': SOFTWARE_ARCHITECTURE,
    'theoretical-cs': THEORETICAL_CS,
    'others': OTHERS,
}
