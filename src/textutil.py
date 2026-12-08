import re

STOP = set("a an the and or of to in on for is are do does i my me we our you your can what which how when where who must "
           "should with at by from it this that be if as there any about need have has will".split())


def tok(t):
    """Lower-case words without common stop words; used by the test and by the agent."""
    return [w for w in re.findall(r"[a-z0-9]+", t.lower()) if w not in STOP]
