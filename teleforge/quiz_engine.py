"""Independent quiz state machine, shared by preview and generated bot."""
import random, time


def begin(settings, now=None):
    order=list(range(len(settings['questions'])))
    if settings['randomize']: random.shuffle(order)
    return dict(order=order,index=0,score=0,answered=False,deadline=(time.monotonic() if now is None else now)+settings['timer'] if settings['timer'] else None)


def answer(settings,state,choice,now=None):
    if state['answered'] or state['index']>=len(state['order']): return None
    question=settings['questions'][state['order'][state['index']]]
    if choice not in range(len(question['options'])): return None
    expired=state['deadline'] is not None and (time.monotonic() if now is None else now)>=state['deadline']
    correct=not expired and choice==question['correct']; state['score']+=int(correct); state['answered']=True
    return ('Time expired.' if expired else 'Correct!' if correct else 'Incorrect.')+' Correct answer: '+question['options'][question['correct']]


def advance(settings,state,now=None):
    if not state['answered'] or state['index']>=len(state['order']): return False
    state['index']+=1; state['answered']=False
    state['deadline']=(time.monotonic() if now is None else now)+settings['timer'] if settings['timer'] else None
    return True
