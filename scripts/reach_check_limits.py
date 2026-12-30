"""Hard limits of the checker. An exhausted limit leaves a record undecided."""

LIMITS = dict(
    steps=250_000,  # evaluated nodes of one script
    total=2_500_000,  # evaluated nodes of one revision
    depth=60,  # nested captured calls
    library=40,  # nested calls inside the library text
    loop=5_000,  # turns of one loop
    choices=60,  # undecided conditions of one script
    scripts=400,  # scripts of one revision
    items=20_000,  # members of one container
    text=200_000,  # characters of one string
    modules=120,  # captured modules of one script
    seconds=600,  # an overrun raises an error, because an answer must not depend on the machine
)
