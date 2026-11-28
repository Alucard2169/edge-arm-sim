"""The torch-free checkpoint reader refuses code (P1-2). Reading real
checkpoints was verified by hand on 2026-11-28 (see sim/torchfree.py);
the weights are not vendored, so that check is not repeated here."""

import os
import pickle
import zipfile

import pytest

from sim.torchfree import load


class _Evil:
    def __reduce__(self):
        return (os.system, ("echo pwned",))


def test_refuses_arbitrary_globals(tmp_path):
    path = tmp_path / "ckpt.pt"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("archive/data.pkl", pickle.dumps(_Evil(), protocol=2))
    with pytest.raises(pickle.UnpicklingError, match="blocked"):
        load(str(path))
