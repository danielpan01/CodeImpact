"""Shared vocabulary for operation reach. No decisions, traversal or source reading here."""

VERSION = "operation-reach-v1"

# One exhausted limit abandons that proposal. None of these are tuned per project.
LIMITS = dict(
    steps=60_000,  # evaluated nodes for one test row, one revision and one branch script
    total=360_000,  # evaluated nodes for one definition over every row, script and revision
    complete=360_000,  # the same total when every path has to be followed to its end
    scripts=192,  # complete branch scripts of one definition in one revision
    paths=48,  # branch scripts explored before giving up on an undetermined condition
    depth=36,  # nested project calls
    loop=1_200,  # iterations of one loop activation
    rows=80,  # parameter rows of one definition
    items=2_000,  # members of one tracked container
    text=6_000,  # characters of one tracked string
    modules=80,  # project modules initialized for one test
)

# The complete list of things a proof may lean on. Anything else must stop the trace.
ASSUMPTIONS = dict(
    external="A call outside the captured source returns normally and leaves the tracked state "
    "that it did not receive alone.",
    opaque="An operation on an untracked value succeeds.",
    assertion="An undecided assertion before the changed operation holds.",
    dependency="An imported distribution that is absent from the snapshot is installed.",
    plugin="A recognized pytest plugin delivers its documented fixture or marker.",
    collection="The runner collects this test definition with its default naming rules. An "
    "undecided skip condition is false, and no project hook or outside star import drops it.",
    decorator="An outside decorator on a collected test runs the decorated body.",
    baseline="The test passes in the base revision, so a branch that ends it with an uncaught "
    "exception is not the one taken.",
    isolation="An outside operation that received no captured definition, name or path does not "
    "enter captured code by itself, and no installed package keeps what another test gave it.",
)

# What has to hold in both revisions before a recommendation can be withdrawn.
OBLIGATIONS = dict(
    paths="Every parameter row and branch script completes without a changed operation.",
    startup="Changed namespace statements only bind names that this test never reads.",
    modules="Both revisions initialize the same captured modules with one owner each.",
    callbacks="Project code handed to an outside operation cannot enter the change.",
    loaders="No outside operation can start project code from a name, path or process.",
    plugins="No unrecognized plugin or changed runner hook takes part.",
    settings="The runner configuration is captured, supported and equal in every relevant fact.",
)

# The reason under `paths` when both proofs of one test hold. One of them is wrong, so neither one
# is used. Every report of contradictions has to look for it, because the proofs are gone.
CONFLICT = "a reach proof and an avoidance proof both hold"

# How much an avoidance proof leans on code outside the snapshot, from least to most.
TIERS = ("closed", "dependency", "isolated")

# How the first changed operation is entered.
KINDS = dict(
    operation="A changed expression or statement starts to evaluate.",
    gap="Control arrives where the other revision has an extra statement.",
    binding="A name whose definition changed is read while the test runs.",
    absent="A lookup passes the place where the other revision defines the name.",
    default="A changed default value is used for an omitted argument.",
)
