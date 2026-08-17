# -*- coding: utf-8 -*-

# The MIT License (MIT) - Copyright (c) Dave Vandenbout.

import shutil
from pathlib import Path

from skidl.part_query import FootprintCache

TEST_DATA_DIR = Path(__file__).resolve().parents[1] / "test_data"
SAMPLE_KICAD_MOD = TEST_DATA_DIR / "kicad6" / "220-3342-00-0602J.kicad_mod"


def test_footprint_cache_loads_nested_table(tmp_path):
    """Nested type Table entries should load footprints from the inner table."""
    footprints_dir = tmp_path / "footprints"
    footprints_dir.mkdir()
    shutil.copy(SAMPLE_KICAD_MOD, footprints_dir / SAMPLE_KICAD_MOD.name)

    inner_table = tmp_path / "inner" / "fp-lib-table"
    inner_table.parent.mkdir()
    inner_table.write_text(
        f"(fp_lib_table\n"
        f'(lib (name TestLib)(type KiCad)(uri {footprints_dir})(options "")(descr ""))\n'
        f")\n"
    )

    outer_dir = tmp_path / "prefs"
    outer_dir.mkdir()
    (outer_dir / "fp-lib-table").write_text(
        f"(fp_lib_table\n"
        f'(lib (name KiCad)(type "Table")(uri {inner_table})(options "")(descr ""))\n'
        f")\n"
    )

    cache = FootprintCache()
    cache.load(str(outer_dir))

    assert "TestLib" in cache
    assert "220-3342-00-0602J" in cache["TestLib"]["modules"]
