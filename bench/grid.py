import gemtest as gmt
from compare import close


def relation(name, inputs, rtol=0):
    mr = gmt.create_metamorphic_relation(
        name, [(False, x) for x in inputs],
        transform=lambda source: [(True, source[1])],
        relation=lambda a, b: close(a, b, rtol),
    )
    return gmt.system_under_test(mr)
