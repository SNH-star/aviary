#!/usr/bin/env python

#=======================================================================
# Author:
#
# Unit tests.
#
# Copyright
#
# This is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# Distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.	See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License.
# If not, see <http://www.gnu.org/licenses/>.
#=======================================================================

import pytest
import os
import tempfile
import os.path
import subprocess
import shutil
import unittest

data = os.path.join(os.path.dirname(__file__), 'data')

if os.environ.get("TEST_REQUEST_GPU", "0") == "1":
    request_gpu = "--request-gpu"
else:
    request_gpu = ""

def setup_output_dir(output_dir):
    try:
        shutil.rmtree(output_dir)
    except FileNotFoundError:
        pass
    os.makedirs(output_dir)

@pytest.mark.expensive
class Tests(unittest.TestCase):
    def test_annotate_default(self):
        output_dir = os.path.join("example", "test_annotate_default")
        setup_output_dir(output_dir)
        cmd = (
            f"aviary annotate "
            f"-o {output_dir}/aviary_out "
            f"--genome-fasta-directory test/data/bins1 "
            f"-n 32 -t 32 "
        )
        subprocess.run(cmd, shell=True, check=True)

        self.assertTrue(os.path.isdir(f"{output_dir}/aviary_out"))
        
        #gtdbtk
        self.assertTrue(os.path.isfile(f"{output_dir}/aviary_out/data/gtdbtk/gtdbtk.bac120.summary.tsv"))
        self.assertGreater(os.path.getsize(f"{output_dir}/aviary_out/data/gtdbtk/gtdbtk.bac120.summary.tsv"), 0)
        # check there are 3 lines in the summary file
        with open(f"{output_dir}/aviary_out/data/gtdbtk/gtdbtk.bac120.summary.tsv") as f:
            lines = f.readlines()
            self.assertEqual(len(lines), 3)

        # eggnog
        self.assertTrue(os.path.isfile(f"{output_dir}/aviary_out/data/eggnog/SemiBin_0.emapper.annotations"))
        self.assertGreater(os.path.getsize(f"{output_dir}/aviary_out/data/eggnog/SemiBin_0.emapper.annotations"), 0)
        self.assertTrue(os.path.isfile(f"{output_dir}/aviary_out/data/eggnog/SemiBin_1.emapper.annotations"))
        self.assertGreater(os.path.getsize(f"{output_dir}/aviary_out/data/eggnog/SemiBin_1.emapper.annotations"), 0)


def test_gtdbtk_rule_clears_existing_output_folder():
    annotation_smk = os.path.join(
        os.path.dirname(__file__), "..", "aviary", "modules", "annotation", "annotation.smk"
    )

    with open(annotation_smk) as f:
        contents = f.read()

    rm_index = contents.find("rm -rf data/gtdbtk")
    classify_index = contents.find("gtdbtk classify_wf")

    assert rm_index != -1
    assert classify_index != -1
    assert rm_index < classify_index

def _gtdbtk_dryrun(extra_args: str) -> str:
    """Return the printed GTDB-Tk command of a dry-run `aviary annotate`."""
    bins = os.path.join(os.path.dirname(__file__), "data", "bins1")
    with tempfile.TemporaryDirectory() as tmpdir:
        cmd = (
            "GTDBTK_DATA_PATH=. CHECKM2DB=. EGGNOG_DATA_DIR=. METABULI_DB_PATH=. "
            "SINGLEM_METAPACKAGE_PATH=. "
            f"aviary annotate --genome-fasta-directory {bins} "
            f"--output {tmpdir}/test --tmpdir {tmpdir} {extra_args} "
            '--dryrun --snakemake-cmds " -p" 2>&1'
        )
        output = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True).stdout
    commands = [line for line in output.splitlines() if "gtdbtk classify_wf" in line]
    assert commands, output
    return commands[0]


def test_gtdbtk_gplace_memory_defaults_to_64g():
    command = _gtdbtk_dryrun("")
    assert "--gplace_max_memory 64G" in command


def test_gtdbtk_gplace_memory_follows_max_memory():
    assert "--gplace_max_memory 128G" in _gtdbtk_dryrun("--max-memory 128")


def test_gtdbtk_gplace_memory_never_exceeds_the_job_request():
    # The first attempt requests at most 256 GB.
    assert "--gplace_max_memory 256G" in _gtdbtk_dryrun("--max-memory 500")


def test_gtdbtk_command_uses_gplace_options():
    command = _gtdbtk_dryrun("--max-threads 24")
    assert "--gplace_cpus 24" in command
    assert "--pplacer_cpus" not in command
    assert "--scratch_dir" not in command


if __name__ == "__main__":
    unittest.main()
