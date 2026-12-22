#- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# ~license~

#- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
from appy.utils import sequenceTypes

#- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
MVT_ERR  = 'Wrong value for attribute "typE".'

#- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
class Slavery:
    '''Manages master/slave relasionships between fields'''

    #- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    #                  Management of attribute field.masterValue
    #- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -

    # A slave field defines one or several "master values", that determine the
    # relationship between the master and slave fields. Basically, there are 2
    # kinds of such relatinships.

    #- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    # 1 | Visibility | The relationship allows to show or hide slave fields,
    #   |            | depending on the value currently selected in the master
    #   |            | field.
    #- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    # 2 |   Value    | The relationship allows to change the values one may
    #   |            | select in a slave widget, depending on the value being
    #   |            | currently selected in the master field. This case implies
    #   |            | that the slave must be a Ref[link] or Select, ie, a field
    #   |            | allowing to pick one value among a list of possibilities.
    #- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -

    # In order to implement case (2), for a given slave field, its attribute
    # slave.masterValue must hold a method that will accept, as unique arg, the
    # (possibly multiple) value as currently selected in the master, and must
    # return the list of possible values the slave may hold in that case.

    # In order to implement case (1), there are 2 more sub-possibilities:
    #- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    # A |   Static   | Attribute slave.masterValue holds the (possibly multiple)
    #   |            | value that must be selected on the master field make the
    #   |            | slave visible.
    #- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    # B |   Dynamic  | Attribute slave.masterValue holds a "tuple method" (=a
    #   |            | method stored as unique tuple element). This method must
    #   |            | accept no arg and must return the value as statically
    #   |            | defined in case (A). Defining such a "tuple method" is a
    #   |            | little cheat allowing to distinguish this case from case
    #   |            | (1).
    #- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -

    #- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    # Consequently, when determining if some master value is a method, there are
    # several cases.
    #- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    NO   = 0  # The master value is not a method at all
    VAL  = 1  #       "          is a method for case (2)
    VIS  = 2  #       "          is a method for case (1)(B)
    ANY  = 3  #       "          is a method, be it VAL or VIS

    ALL  = 1, 2 # Denotes all types of methods among the previous values
    #- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -

    @classmethod
    def getMethodType(class_, v):
        '''Returns the "method type" for this master p_value'''
        # The method type is defined by the hereabove-defined constants NO→ANY
        if callable(v):
            r = class_.VAL
        elif isinstance(v, tuple) and len(v) == 1 and callable(v[0]):
            r = class_.VIS
        else:
            r = class_.NO
        return r

    @classmethod
    def isMethodValue(class_, v, typE=ANY):
        '''Is this master p_v(alue) a method ?'''
        # The method returns True only if p_v is a method of the passed p_typE.
        # The possible types are described by the hereabove-defined constants.
        #
        # Determine the type of method stored on p_v
        vType = class_.getMethodType(v)
        # Compute the result
        return (vType in class_.ALL) if (typE==class_.ANY) else (vType==typE)

    @classmethod
    def initMasterValue(class_, v):
        '''Standardizes p_v, being used as value for some attribute
           field.masterValue, as a list of strings, excepted if p_v is a
           method.'''
        # Return p_v as-is if it is a method, or a method wrapped in a 1-tuple
        if class_.isMethodValue(v): return v
        # Standardize p_v as a list of strings
        if not isinstance(v, bool) and not v:
            r = []
        elif not isinstance(v, sequenceTypes):
            r = [v]
        else:
            r = v
        return [str(v) for v in r]

    @classmethod
    def getSlaveCss(class_, o, master, slave, layout):
        '''Get the master-related CSS class(es) to set on a tag corresponding to
           this p_slave field, to be rendered on that p_layout.'''
        r = f'slave*{master.getMasterTag(layout)}*'
        val = slave.masterValue
        vType = class_.getMethodType(val)
        if vType == class_.VAL:
            # An ajax-based master/slave relationship
            r = f'{r}+'
        else:
            # A JS-, visibility-based master/slave relationship...
            if vType == class_.VIS:
                # ... whose master values are dynamic
                vals = class_.initMasterValue(val[0](o))
            else:
                # ... whose master values are static
                vals = val
            r = f"{r}{'*'.join(vals)}"
        return r
#- - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
