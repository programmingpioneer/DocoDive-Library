"""Shared content shape. Course modules contain data, never execute student examples."""

def L(title, explanation, example, task, check, question, options, answer, why):
    if not all(isinstance(v,str) and v.strip() for v in (title,explanation,example,task,check,question,why)):
        raise ValueError('A lesson needs complete authored explanations and examples.')
    if len(options)!=3 or len(set(options))!=3 or any(not isinstance(v,str) or not v.strip() for v in options):
        raise ValueError('A question needs three distinct options.')
    if type(answer) is not int or answer not in (0,1,2):
        raise ValueError('A question needs one valid correct option.')
    return dict(title=title,explanation=explanation,example=example,task=task,check=check,
                quiz=dict(question=question,options=list(options),answer=answer,explanation=why))
