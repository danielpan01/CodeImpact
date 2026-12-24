"""Offline-only successor. All slices share one predecessor analysis."""

from scripts import retry_policy, transfer_setup
from scripts.postponed_imports import require


class Experiment:
    def __init__(self, metadata=None, *, version=(3, 10), slices="abc", withhold=True):
        if slices not in ("", "a", "b", "c", "ab", "abc"):
            raise ValueError("Unsupported slice combination")
        self.metadata = metadata or {}
        self.slices = slices
        self.withhold = withhold
        self.version = version
        dispatch = slices.removesuffix("c")
        if dispatch:
            from scripts import transfer_dispatch

            self.parent = transfer_dispatch.Experiment(metadata, version=version, slices=dispatch)
            self.frozen = self.parent.parent
        else:
            self.frozen = self.parent = retry_policy.Experiment(metadata, version=version)
        self.proof = {}
        self.bypasses = {}
        self.exits = {}

    def analyze(self, request, **settings):
        self.request = request
        report = self.parent.analyze(request, **settings)
        if self.parent is not self.frozen:
            self.proof, self.bypasses = self.parent.proof, self.parent.bypasses
        self.setup = {}
        if "a" in self.slices and self.version == (3, 10) and settings.get("reexports", True):
            self.setup = transfer_setup.prove(request, report, self.metadata)
            if self.setup:
                transfer_setup.upgrade(report, self.setup)
                self.proof = self.proof | self.setup
        self.exits = {}
        if "c" in self.slices and self.version == (3, 10) and settings.get("reexports", True):
            from scripts import transfer_exits

            self.exits = transfer_exits.refine(
                request,
                report,
                withhold=self.withhold,
                bypasses=self.frozen.bypasses,
                delegated=self.bypasses,
            )
        return report

    def build_index(self, snapshot, **settings):
        index = self.parent.build_index(snapshot, **settings)
        side = "before" if snapshot is self.request.base else "after"
        for sid, record in self.setup.items():
            row = record[side]
            require(
                transfer_setup.trace(
                    snapshot,
                    sid,
                    row["path"][-1],
                    self.metadata.get("base" if side == "before" else "head", {}),
                )
                == row
            )
            transfer_setup.add(index, sid, row)
        return index
