# ~license~
# ------------------------------------------------------------------------------

'''Base evaluators to use for evaluating pod/px expressions and statement
   parts.'''

# ------------------------------------------------------------------------------
import re

# ------------------------------------------------------------------------------
# As explained in the pod Renderer's constructor, various evaluators can be
# used, depending on your attitude towards security and programming comfort.

# Class Evaluator below is the default appy.pod Evaluator, and also the base
# class to any other Appy built-in or to-build evaluator. When the pod renderer
# is called with evaluator=None (which is the default), an instance of this
# Evaluator class is created and used.

# Class Compromiser tries to establish a well-balanced compromise between
# coders' power and security. Its objective is to let coders express themselves
# while preventing the use of most (in)famous risky Python functions and
# statements. The name of this evaluator has also been chosen for is polysemy:
# by using it, will your production servers be compromised ?

# Finally, for paranoia enthusiasts or large development teams, module
# appy/pod/restricted.py proposes an evaluator that integrates RestrictedPython
# into appy.pod (see details there).

# ------------------------------------------------------------------------------
class Evaluator:
    '''Wrapper around the built-in Python function "eval"'''

    def run(self, expression, context):
        '''Evaluates p_expression in this p_context'''
        # Evaluate p_expression
        return eval(expression, context)
        # Note that the "eval" function adds, within p_context, if not already
        # present, the Python built-ins at key '__builtins__'.
        # context['__builtins__'] is similar to the homonym entry in dict
        # globals().

    def updateContext(self, context):
        '''The standard evaluator does not need to update the p_context'''

# ------------------------------------------------------------------------------
class Compromiser(Evaluator):
    '''Evaluator being less permissive than the standard Evaluator class, but
       not as strict as the RestrictedPython-based evaluator.'''

    # Instances of this class will be raised if the compromiser finds a
    # disallowed element in a pod expression or statement part.

    class Disallowed(Exception): pass

    # Texts explaining that a disallowed element was found
    DIS_MSG = 'Disallowed element found in: "%s".'
    DU_MSG  = 'Attributes, methods or variables having pattern __<name>__ ' \
              'are disallowed. One has been found in "%s".'

    # Names of standard functions and statements one may not use within pod
    # expressions or statement parts.

    banned = ['exec', 'execfile', 'eval', 'input', 'compile', 'reload',
              'globals', 'locals', 'vars', 'dir', 'getattr', 'setattr',
              'hasattr', 'delattr', 'open', 'print', 'import', 'del', 'global',
              'file', 'type', 'object', 'super', 'exit', 'quit', 'raw_input',
              'help', 'license', 'credits', 'copyright',
              # Avoid memory overflows
              'range', 'xrange', 'pow', 'bytearray', 'buffer', 'sorted', 'map',
              'zip', 'sum']

    # Regular expression representing a Python method name surrounded by double
    # underscores.
    underscored = re.compile('__\w+__')

    # In order to compute the regex allowing to find a banned term, we need to
    # define the term's chars being allowed immediately before and after each
    # term. Let's call this the term's "surroundings". For example, if "compile"
    # is a banned term, "re.compile" should not: the dot should be part of the
    # surroundings. Any other alphanumeric char should also be part of the
    # term's surroundings: "mycompile", "compileme", or "compile123" must be
    # allowed. Similarly, chars representing single (') and double (") quotes
    # are part of the surroundings: finding the termr "compile" within a string
    # is not a problem.
    bannedSurroundings = '[a-zA-Z0-9_.\'"\-]'

    @classmethod
    def getBannedRex(class_, banned=None):
        '''Builds and return the regular expression allowing to detect the use
           of these p_banned terms, or p_class_.banned if p_banned is None.'''
        # Get the list of terms to ban
        names = '|'.join(banned or class_.banned)
        # The regex starts with a negative lookbehind assertion and ends with a
        # negative lookahead one: the objective is to avoid matching a banned
        # name if it is part of a larger name. See explanations about
        # v_bannedSurroudings hereabove: it stores the regex part defining these
        # assertions.
        suR = class_.bannedSurroundings
        return re.compile('(?<!%s)(%s)(?!%s)' % (suR, names, suR))

    def __init__(self, banned=None, ban__=True):
        '''Compromiser's constructor'''
        # p_banned may contain names of functions or statements one may not use.
        # If None, defaults to Compromiser.banned.
        self.banned = self.getBannedRex(banned)
        # Must methods whose names are surrounded by double underscores be
        # banned ?
        self.ban__ = ban__

    def run(self, expr, context):
        '''Evaluates this p_expr(ession) in this p_context'''
        if self.banned.search(expr):
            C = Compromiser
            raise C.Disallowed(C.DIS_MSG % expr)
        if self.ban__ and self.underscored.search(expr):
            C = Compromiser
            raise C.Disallowed(C.DU_MSG % expr)
        # If we are here, p_expr can safely be evaluated
        return Evaluator.run(self, expr, context)
# ------------------------------------------------------------------------------
