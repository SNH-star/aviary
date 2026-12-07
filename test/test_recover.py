#!/usr/bin/env python3

import argparse
import logging
import unittest
import os
import re
import shutil
import sys
import subprocess
import tempfile
import extern
from unittest import mock
from snakemake.common.configfile import load_configfile

path_to_data = os.path.join(os.path.dirname(os.path.realpath(__file__)),'data')

FORWARD_READS = os.path.join(path_to_data, "wgsim.1.fq.gz")
REVERSE_READS = os.path.join(path_to_data, "wgsim.2.fq.gz")
ASSEMBLY = os.path.join(path_to_data, "assembly.fasta")

class Tests(unittest.TestCase):
    def test_read_permissions(self):
        """Test with a non-readable fastq input fastq file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a file with no read permissions
            no_read_permissions = os.path.join(tmpdir, "no_read_permissions.fq.gz")
            with open(no_read_permissions, 'w') as f:
                f.write(">abc\nACGT\n")
            os.chmod(no_read_permissions, 0o200)

            cmd = (
                f"GTDBTK_DATA_PATH=. "
                f"CHECKM2DB=. "
                f"EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. "
                f"SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--assembly {ASSEMBLY} "
                f"-1 {no_read_permissions} "
                f"-2 {REVERSE_READS} "
                f"--output {tmpdir}/test "
            )
            try:
                output = extern.run(cmd)
                # If the command succeeds, it should not
                # raise an exception, so we fail the test.
                raise AssertionError("Command should have failed due to read permissions error.")
            except extern.ExternCalledProcessError as e:
                output = str(e)
                self.assertTrue(" Please check permissions." in output)

            cmd = (
                f"GTDBTK_DATA_PATH=. "
                f"CHECKM2DB=. "
                f"EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. "
                f"SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--assembly {ASSEMBLY} "
                f"-1 {FORWARD_READS} "
                f"-2 {no_read_permissions} "
                f"--output {tmpdir}/test "
            )
            try:
                output = extern.run(cmd)
                # If the command succeeds, it should not
                # raise an exception, so we fail the test.
                raise AssertionError("Command should have failed due to read permissions error.")
            except extern.ExternCalledProcessError as e:
                output = str(e)
                self.assertTrue(" Please check permissions." in output)

            cmd = (
                f"GTDBTK_DATA_PATH=. "
                f"CHECKM2DB=. "
                f"EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. "
                f"SINGLEM_METAPACKAGE_PATH=. "
                f"aviary assemble "
                f"--interleaved {no_read_permissions} "
                f"--output {tmpdir}/test "
            )
            try:
                output = extern.run(cmd)
                # If the command succeeds, it should not
                # raise an exception, so we fail the test.
                raise AssertionError("Command should have failed due to read permissions error.")
            except extern.ExternCalledProcessError as e:
                output = str(e)
                self.assertTrue(" Please check permissions." in output)

    def test_recover_simple_inputs(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = (
                f"GTDBTK_DATA_PATH=. "
                f"CHECKM2DB=. "
                f"EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. "
                f"SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--assembly {ASSEMBLY} "
                f"-1 {FORWARD_READS} "
                f"-2 {REVERSE_READS} "
                f"--output {tmpdir}/test "
                f"--dryrun --tmpdir {tmpdir} "
                #f"--snakemake-cmds \" --quiet\" "
            )
            output = extern.run(cmd)

            # Binners
            self.assertTrue("prepare_binning_files" in output)
            self.assertTrue("get_bam_indices" in output)
            self.assertTrue("metabat_sens" in output)
            self.assertTrue("metabat_spec" in output)
            self.assertTrue("metabat_ssens" in output)
            self.assertTrue("metabat_sspec" in output)
            self.assertTrue("metabat2" in output)
            self.assertTrue("maxbin2" not in output)
            self.assertTrue("rosella" in output)
            self.assertTrue("semibin" in output)
            self.assertTrue("vamb" in output)
            self.assertTrue("concoct" not in output)
            self.assertTrue("das_tool" in output)

            # Refinery
            self.assertTrue("checkm_metabat2" in output)
            self.assertTrue("refine_metabat2" in output)
            self.assertTrue("checkm_rosella" in output)
            self.assertTrue("refine_rosella" in output)
            self.assertTrue("checkm_semibin" in output)
            self.assertTrue("refine_semibin" in output)
            self.assertTrue("checkm_das_tool" in output)
            self.assertTrue("refine_dastool" in output)

            # Extras
            self.assertTrue("gtdbtk" in output)
            self.assertTrue("get_abundances" in output)
            self.assertFalse("singlem_pipe_reads" in output)
            self.assertFalse("singlem_appraise" in output)
            self.assertTrue("finalise_stats" in output)
            self.assertTrue("recover_mags" in output)

            # Unnecessary
            self.assertTrue("complete_assembly_with_qc" not in output)

    def test_recover_skip_binners(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = (
                f"GTDBTK_DATA_PATH=. "
                f"CHECKM2DB=. "
                f"EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. "
                f"SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--assembly {ASSEMBLY} "
                f"-1 {FORWARD_READS} "
                f"-2 {REVERSE_READS} "
                f"--output {tmpdir}/test "
                f"--skip-binners metabat "
                f"--dryrun --tmpdir {tmpdir} "
                #f"--snakemake-cmds \" --quiet\" "
            )
            output = extern.run(cmd)

            # Binners
            self.assertTrue("prepare_binning_files" in output)
            self.assertTrue("get_bam_indices" in output)
            self.assertTrue("metabat_sens" not in output)
            self.assertTrue("metabat_spec" not in output)
            self.assertTrue("metabat_ssens" not in output)
            self.assertTrue("metabat_sspec" not in output)
            self.assertTrue("metabat2" not in output)
            self.assertTrue("maxbin2" not in output)
            self.assertTrue("rosella" in output)
            self.assertTrue("semibin" in output)
            self.assertTrue("vamb" in output)
            self.assertTrue("concoct" not in output)
            self.assertTrue("das_tool" in output)

            # Refinery
            self.assertTrue("checkm_metabat2" not in output)
            self.assertTrue("refine_metabat2" not in output)
            self.assertTrue("checkm_rosella" in output)
            self.assertTrue("refine_rosella" in output)
            self.assertTrue("checkm_semibin" in output)
            self.assertTrue("refine_semibin" in output)
            self.assertTrue("checkm_das_tool" in output)
            self.assertTrue("refine_dastool" in output)

            # Extras
            self.assertTrue("gtdbtk" in output)
            self.assertTrue("get_abundances" in output)
            self.assertFalse("singlem_pipe_reads" in output)
            self.assertFalse("singlem_appraise" in output)
            self.assertTrue("finalise_stats" in output)
            self.assertTrue("recover_mags" in output)

            # Unnecessary
            self.assertTrue("complete_assembly_with_qc" not in output)

    def test_recover_strobealign_aemb_auto_skips_bam_only_binners(self):
        """--short-read-mapper strobealign-aemb never produces a BAM file, so
        BAM-only binners (semibin/concoct/comebin/quickbin/metacat) must be
        auto-skipped with a warning rather than failing deep in the DAG.
        Coverage-table binners (rosella/metabat2/vamb) are unaffected."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = (
                f"GTDBTK_DATA_PATH=. "
                f"CHECKM2DB=. "
                f"EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. "
                f"SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--assembly {ASSEMBLY} "
                f"-1 {FORWARD_READS} "
                f"-2 {REVERSE_READS} "
                f"--short-read-mapper strobealign-aemb "
                f"--output {tmpdir}/test "
                f"--dryrun --tmpdir {tmpdir} "
            )
            result = subprocess.run(
                ["bash", "-o", "pipefail", "-c", cmd],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            self.assertEqual(result.returncode, 0)
            stdout = result.stdout.decode()
            stderr = result.stderr.decode()

            self.assertIn("strobealign-aemb produces no BAM file", stderr)
            self.assertIn("semibin", stderr)
            self.assertIn("metacat", stderr)

            # concoct/comebin/quickbin are already skipped by default (see
            # test_recover_skip_binners), so semibin and metacat (a default
            # binner) are the rules this auto-skip newly removes from the DAG here.
            self.assertNotRegex(stdout, r"rule semibin:")
            self.assertNotRegex(stdout, r"rule metacat:")
            self.assertNotRegex(stdout, r"rule concoct:")
            self.assertNotRegex(stdout, r"rule comebin:")
            self.assertNotRegex(stdout, r"rule quickbin:")
            self.assertRegex(stdout, r"rule rosella:")
            self.assertRegex(stdout, r"rule metabat2:")
            self.assertRegex(stdout, r"rule vamb:")

            config_path = os.path.join(tmpdir, "test", "config.yaml")
            self.assertTrue(os.path.exists(config_path))
            config = load_configfile(config_path)
            for binner in ("semibin", "concoct", "comebin", "quickbin"):
                self.assertIn(binner, config["skip_binners"])

    def test_recover_quickbin(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = (
                f"GTDBTK_DATA_PATH=. "
                f"CHECKM2DB=. "
                f"EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. "
                f"SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--assembly {ASSEMBLY} "
                f"-1 {FORWARD_READS} "
                f"-2 {REVERSE_READS} "
                f"--extra-binners quickbin "
                f"--output {tmpdir}/test "
                f"--dryrun --tmpdir {tmpdir} "
                # f"--snakemake-cmds \" --quiet\" "
            )
            output = extern.run(cmd)

            self.assertTrue("quickbin" in output)

    def test_recover_no_singlem(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = (
                f"GTDBTK_DATA_PATH=. "
                f"CHECKM2DB=. "
                f"EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. "
                f"SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--skip-singlem "
                f"--assembly {ASSEMBLY} "
                f"-1 {FORWARD_READS} "
                f"-2 {REVERSE_READS} "
                f"--output {tmpdir}/test "
                f"--dryrun --tmpdir {tmpdir} "
                #f"--snakemake-cmds \" --quiet\" "
            )
            output = extern.run(cmd)

            # Binners
            self.assertTrue("prepare_binning_files" in output)
            self.assertTrue("get_bam_indices" in output)
            self.assertTrue("metabat_sens" in output)
            self.assertTrue("metabat_spec" in output)
            self.assertTrue("metabat_ssens" in output)
            self.assertTrue("metabat_sspec" in output)
            self.assertTrue("metabat2" in output)
            self.assertTrue("maxbin2" not in output)
            self.assertTrue("rosella" in output)
            self.assertTrue("semibin" in output)
            self.assertTrue("vamb" in output)
            self.assertTrue("concoct" not in output)
            self.assertTrue("das_tool" in output)

            # Refinery
            self.assertTrue("checkm_metabat2" in output)
            self.assertTrue("refine_metabat2" in output)
            self.assertTrue("checkm_rosella" in output)
            self.assertTrue("refine_rosella" in output)
            self.assertTrue("checkm_semibin" in output)
            self.assertTrue("refine_semibin" in output)
            self.assertTrue("checkm_das_tool" in output)
            self.assertTrue("refine_dastool" in output)

            # Extras
            self.assertTrue("gtdbtk" in output)
            self.assertTrue("get_abundances" in output)
            self.assertFalse("singlem_pipe_reads" in output)
            self.assertFalse("singlem_appraise" in output)
            self.assertTrue("finalise_stats" in output)
            self.assertTrue("recover_mags" in output)

            # Unnecessary
            self.assertTrue("complete_assembly_with_qc" not in output)

    def test_recover_no_abundances(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = (
                f"GTDBTK_DATA_PATH=. "
                f"CHECKM2DB=. "
                f"EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. "
                f"SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--skip-abundances "
                f"--assembly {ASSEMBLY} "
                f"-1 {FORWARD_READS} "
                f"-2 {REVERSE_READS} "
                f"--output {tmpdir}/test "
                f"--dryrun --tmpdir {tmpdir} "
                #f"--snakemake-cmds \" --quiet\" "
            )
            output = extern.run(cmd)

            # Binners
            self.assertTrue("prepare_binning_files" in output)
            self.assertTrue("get_bam_indices" in output)
            self.assertTrue("metabat_sens" in output)
            self.assertTrue("metabat_spec" in output)
            self.assertTrue("metabat_ssens" in output)
            self.assertTrue("metabat_sspec" in output)
            self.assertTrue("metabat2" in output)
            self.assertTrue("maxbin2" not in output)
            self.assertTrue("rosella" in output)
            self.assertTrue("semibin" in output)
            self.assertTrue("vamb" in output)
            self.assertTrue("concoct" not in output)
            self.assertTrue("das_tool" in output)

            # Refinery
            self.assertTrue("checkm_metabat2" in output)
            self.assertTrue("refine_metabat2" in output)
            self.assertTrue("checkm_rosella" in output)
            self.assertTrue("refine_rosella" in output)
            self.assertTrue("checkm_semibin" in output)
            self.assertTrue("refine_semibin" in output)
            self.assertTrue("checkm_das_tool" in output)
            self.assertTrue("refine_dastool" in output)

            # Extras
            self.assertTrue("gtdbtk" in output)
            self.assertTrue("get_abundances" not in output)
            self.assertFalse("singlem_pipe_reads" in output)
            self.assertFalse("singlem_appraise" in output)
            self.assertTrue("finalise_stats" in output)
            self.assertTrue("recover_mags" in output)

            # Unnecessary
            self.assertTrue("complete_assembly_with_qc" not in output)

    def test_recover_no_taxonomy(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = (
                f"GTDBTK_DATA_PATH=. "
                f"CHECKM2DB=. "
                f"EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. "
                f"SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--skip-taxonomy "
                f"--assembly {ASSEMBLY} "
                f"-1 {FORWARD_READS} "
                f"-2 {REVERSE_READS} "
                f"--output {tmpdir}/test "
                f"--dryrun --tmpdir {tmpdir} "
                #f"--snakemake-cmds \" --quiet\" "
            )
            output = extern.run(cmd)

            # Binners
            self.assertTrue("prepare_binning_files" in output)
            self.assertTrue("get_bam_indices" in output)
            self.assertTrue("metabat_sens" in output)
            self.assertTrue("metabat_spec" in output)
            self.assertTrue("metabat_ssens" in output)
            self.assertTrue("metabat_sspec" in output)
            self.assertTrue("metabat2" in output)
            self.assertTrue("maxbin2" not in output)
            self.assertTrue("rosella" in output)
            self.assertTrue("semibin" in output)
            self.assertTrue("vamb" in output)
            self.assertTrue("concoct" not in output)
            self.assertTrue("das_tool" in output)

            # Refinery
            self.assertTrue("checkm_metabat2" in output)
            self.assertTrue("refine_metabat2" in output)
            self.assertTrue("checkm_rosella" in output)
            self.assertTrue("refine_rosella" in output)
            self.assertTrue("checkm_semibin" in output)
            self.assertTrue("refine_semibin" in output)
            self.assertTrue("checkm_das_tool" in output)
            self.assertTrue("refine_dastool" in output)

            # Extras
            self.assertTrue("gtdbtk" not in output)
            self.assertTrue("get_abundances" in output)
            self.assertFalse("singlem_pipe_reads" in output)
            self.assertFalse("singlem_appraise" in output)
            self.assertTrue("finalise_stats" in output)
            self.assertTrue("recover_mags" in output)

            # Unnecessary
            self.assertTrue("complete_assembly_with_qc" not in output)

    def test_recover_binning_only(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = (
                f"GTDBTK_DATA_PATH=. "
                f"CHECKM2DB=. "
                f"EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. "
                f"SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--binning-only "
                f"--assembly {ASSEMBLY} "
                f"-1 {FORWARD_READS} "
                f"-2 {REVERSE_READS} "
                f"--output {tmpdir}/test "
                f"--dryrun --tmpdir {tmpdir} "
                #f"--snakemake-cmds \" --quiet\" "
            )
            output = extern.run(cmd)
            print(output)

            # Binners
            self.assertTrue("prepare_binning_files" in output)
            self.assertTrue("get_bam_indices" in output)
            self.assertTrue("metabat_sens" in output)
            self.assertTrue("metabat_spec" in output)
            self.assertTrue("metabat_ssens" in output)
            self.assertTrue("metabat_sspec" in output)
            self.assertTrue("metabat2" in output)
            self.assertTrue("maxbin2" not in output)
            self.assertTrue("rosella" in output)
            self.assertTrue("semibin" in output)
            self.assertTrue("vamb" in output)
            self.assertTrue("concoct" not in output)
            self.assertTrue("das_tool" in output)

            # Refinery
            self.assertTrue("checkm_metabat2" in output)
            self.assertTrue("refine_metabat2" in output)
            self.assertTrue("checkm_rosella" in output)
            self.assertTrue("refine_rosella" in output)
            self.assertTrue("checkm_semibin" in output)
            self.assertTrue("refine_semibin" in output)
            self.assertTrue("checkm_das_tool" in output)
            self.assertTrue("refine_dastool" in output)

            # Extras
            self.assertTrue("gtdbtk" not in output)
            self.assertTrue("get_abundances" not in output)
            self.assertFalse("singlem_pipe_reads" in output)
            self.assertFalse("singlem_appraise" in output)
            self.assertTrue("finalise_stats" in output)
            self.assertTrue("recover_mags" in output)

            # Unnecessary
            self.assertTrue("complete_assembly_with_qc" not in output)

    def test_recover_config(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = (
                f"GTDBTK_DATA_PATH=. "
                f"CHECKM2DB=. "
                f"EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. "
                f"SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--refinery-max-iterations 3 "
                f"--min-completeness 62 "
                f"--max-contamination 3 "
                f"--max-threads 8 "
                f"--assembly {ASSEMBLY} "
                f"-1 {FORWARD_READS} "
                f"-2 {REVERSE_READS} "
                f"--output {tmpdir}/test --tmpdir {tmpdir} "
                f"--dryrun "
                #f"--snakemake-cmds \" --quiet\" "
            )
            extern.run(cmd)

            config_path = os.path.join(tmpdir, "test", "config.yaml")
            self.assertTrue(os.path.exists(config_path))
            config = load_configfile(config_path)

            self.assertEqual(config["refinery_max_iterations"], 3)
            self.assertEqual(config["pplacer_threads"], 8)
            self.assertEqual(config["filter_bins_min_completeness"], 62.0)
            self.assertEqual(config["filter_bins_max_contamination"], 3.0)
            self.assertEqual(config["semibin_mode"], "single")

    def test_recover_semibin_mode_config(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = (
                f"GTDBTK_DATA_PATH=. "
                f"CHECKM2DB=. "
                f"EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. "
                f"SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--semibin-mode multi "
                f"--assembly {ASSEMBLY} "
                f"-1 {FORWARD_READS} "
                f"-2 {REVERSE_READS} "
                f"--output {tmpdir}/test --tmpdir {tmpdir} "
                f"--dryrun "
                #f"--snakemake-cmds \" --quiet\" "
            )
            extern.run(cmd)

            config_path = os.path.join(tmpdir, "test", "config.yaml")
            self.assertTrue(os.path.exists(config_path))
            config = load_configfile(config_path)

            self.assertEqual(config["semibin_mode"], "multi")

    def test_recover_semibin_multi_single_assembly_warning(self):
        """A single assembly with --semibin-mode multi should warn but not fail."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = (
                f"GTDBTK_DATA_PATH=. "
                f"CHECKM2DB=. "
                f"EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. "
                f"SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--semibin-mode multi "
                f"--assembly {ASSEMBLY} "
                f"-1 {FORWARD_READS} "
                f"-2 {REVERSE_READS} "
                f"--output {tmpdir}/test --tmpdir {tmpdir} "
                f"--dryrun"
            )
            result = subprocess.run(
                ["bash", "-o", "pipefail", "-c", cmd],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            # Run must succeed — warning does not abort the pipeline
            self.assertEqual(result.returncode, 0)
            stderr = result.stderr.decode()
            self.assertIn("--semibin-mode multi", stderr)
            self.assertIn("only one assembly", stderr)

    def test_recover_multiple_assemblies_default_mode_fails_clearly(self):
        """Multiple assemblies without --semibin-mode multi must fail loudly,
        not silently bin only one assembly or silently ignore the others.

        Uses two distinct file paths (processor.py dedupes --assembly by
        os.path.abspath, so passing the same path twice would collapse to a
        single assembly and never trigger this check at all).
        """
        with tempfile.TemporaryDirectory() as tmpdir:
            assembly_2 = os.path.join(tmpdir, "assembly_2.fasta")
            shutil.copyfile(ASSEMBLY, assembly_2)

            cmd = (
                f"GTDBTK_DATA_PATH=. "
                f"CHECKM2DB=. "
                f"EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. "
                f"SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--assembly {ASSEMBLY} {assembly_2} "
                f"-1 {FORWARD_READS} "
                f"-2 {REVERSE_READS} "
                f"--output {tmpdir}/test --tmpdir {tmpdir} "
                f"--dryrun"
            )
            result = subprocess.run(
                ["bash", "-o", "pipefail", "-c", cmd],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            self.assertNotEqual(result.returncode, 0)
            stderr = result.stderr.decode()
            self.assertIn("Multiple assemblies provided", stderr)
            self.assertIn("--semibin-mode", stderr)

    def test_recover_semibin_multi_no_assembly_fails_clearly(self):
        """--semibin-mode multi with no --assembly (reads-only) must fail
        loudly rather than reaching SemiBin2's concatenate_fasta with an
        empty input list."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = (
                f"GTDBTK_DATA_PATH=. "
                f"CHECKM2DB=. "
                f"EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. "
                f"SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--semibin-mode multi "
                f"-1 {FORWARD_READS} "
                f"-2 {REVERSE_READS} "
                f"--output {tmpdir}/test --tmpdir {tmpdir} "
                f"--dryrun"
            )
            result = subprocess.run(
                ["bash", "-o", "pipefail", "-c", cmd],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            self.assertNotEqual(result.returncode, 0)
            stderr = result.stderr.decode()
            self.assertIn("--semibin-mode multi requires at least two assemblies", stderr)

    def test_recover_semibin_multi_dag_wiring(self):
        """Two assemblies + --semibin-mode multi must select the multi-sample
        rules/subcommand in the DAG, not just set the config value."""
        with tempfile.TemporaryDirectory() as tmpdir:
            assembly_2 = os.path.join(tmpdir, "assembly_2.fasta")
            shutil.copyfile(ASSEMBLY, assembly_2)

            cmd = (
                f"GTDBTK_DATA_PATH=. "
                f"CHECKM2DB=. "
                f"EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. "
                f"SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--semibin-mode multi "
                f"--assembly {ASSEMBLY} {assembly_2} "
                f"-1 {FORWARD_READS} "
                f"-2 {REVERSE_READS} "
                f"--output {tmpdir}/test --tmpdir {tmpdir} "
                f"--dryrun"
            )
            result = subprocess.run(
                ["bash", "-o", "pipefail", "-c", cmd],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            self.assertEqual(result.returncode, 0)
            output = result.stdout.decode() + result.stderr.decode()
            self.assertIn("semibin_multi_prepare", output)
            self.assertIn("semibin_multi_bams", output)

            config_path = os.path.join(tmpdir, "test", "config.yaml")
            self.assertTrue(os.path.exists(config_path))
            config = load_configfile(config_path)
            self.assertEqual(config["semibin_mode"], "multi")
            self.assertEqual(len(config["fasta"]), 2)

    def test_recover_config_many_threads(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = (
                f"GTDBTK_DATA_PATH=. "
                f"CHECKM2DB=. "
                f"EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. "
                f"SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--max-threads 128 "
                f"--assembly {ASSEMBLY} "
                f"-1 {FORWARD_READS} "
                f"-2 {REVERSE_READS} "
                f"--output {tmpdir}/test --tmpdir {tmpdir} "
                f"--dryrun "
                #f"--snakemake-cmds \" --quiet\" "
            )
            extern.run(cmd)

            config_path = os.path.join(tmpdir, "test", "config.yaml")
            self.assertTrue(os.path.exists(config_path))
            config = load_configfile(config_path)

            self.assertEqual(config["refinery_max_iterations"], 5)
            self.assertEqual(config["pplacer_threads"], 8)
            self.assertEqual(config["filter_bins_min_completeness"], 50.0)
            self.assertEqual(config["filter_bins_max_contamination"], 5.0)

    def test_recover_config_many_pplacer_threads(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = (
                f"GTDBTK_DATA_PATH=. "
                f"CHECKM2DB=. "
                f"EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. "
                f"SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--max-threads 128 "
                f"--pplacer-threads 32 "
                f"--assembly {ASSEMBLY} "
                f"-1 {FORWARD_READS} "
                f"-2 {REVERSE_READS} "
                f"--output {tmpdir}/test --tmpdir {tmpdir} "
                f"--dryrun "
                #f"--snakemake-cmds \" --quiet\" "
            )
            extern.run(cmd)

            config_path = os.path.join(tmpdir, "test", "config.yaml")
            self.assertTrue(os.path.exists(config_path))
            config = load_configfile(config_path)

            self.assertEqual(config["refinery_max_iterations"], 5)
            self.assertEqual(config["pplacer_threads"], 32)
            self.assertEqual(config["filter_bins_min_completeness"], 50.0)
            self.assertEqual(config["filter_bins_max_contamination"], 5.0)

    def test_mapper_config_defaults(self):
        # --short-read-mapper/--long-read-mapper default to None in argparse so
        # that "the user chose this" is distinguishable from "unset"; these pin
        # the resolved values that actually reach the workflow, which must stay
        # strobealign/rammap. The two model keys are written as the string
        # "none" rather than omitted, because the .smk rules interpolate them
        # unconditionally and a missing key is a KeyError at parse time.
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = (
                f"GTDBTK_DATA_PATH=. CHECKM2DB=. EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--assembly {ASSEMBLY} "
                f"-1 {FORWARD_READS} "
                f"-2 {REVERSE_READS} "
                f"--output {tmpdir}/test --tmpdir {tmpdir} --dryrun "
            )
            extern.run(cmd)
            config = load_configfile(os.path.join(tmpdir, "test", "config.yaml"))

            self.assertEqual(config["short_read_mapper"], "strobealign")
            self.assertEqual(config["long_read_mapper"], "rammap")
            self.assertEqual(config["long_read_mapper_model"], "none")
            self.assertEqual(config["minibwa_params"], "none")

    def test_mapper_config_with_explicit_selection(self):
        # bwa-mem resolves to a CoverM -p value verbatim; a --short-read-mapper
        # -model is folded into short_read_mapper rather than kept separate,
        # since that is the form CoverM and polish.py both consume.
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = (
                f"GTDBTK_DATA_PATH=. CHECKM2DB=. EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--assembly {ASSEMBLY} "
                f"-1 {FORWARD_READS} "
                f"-2 {REVERSE_READS} "
                f"--short-read-mapper minimap2 --short-read-mapper-model sr "
                f"--output {tmpdir}/test --tmpdir {tmpdir} --dryrun "
            )
            extern.run(cmd)
            config = load_configfile(os.path.join(tmpdir, "test", "config.yaml"))

            self.assertEqual(config["short_read_mapper"], "minimap2-sr")

    def test_minibwa_params_reach_the_config_verbatim(self):
        # The value starts with '-', so it has to survive argparse here and
        # shell-quoting in binning.smk/qc.smk on the way back out.
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = (
                f"GTDBTK_DATA_PATH=. CHECKM2DB=. EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover "
                f"--assembly {ASSEMBLY} "
                f"-1 {FORWARD_READS} "
                f"-2 {REVERSE_READS} "
                f"--short-read-mapper minibwa --minibwa-params '-x lr' "
                f"--output {tmpdir}/test --tmpdir {tmpdir} --dryrun "
            )
            extern.run(cmd)
            config = load_configfile(os.path.join(tmpdir, "test", "config.yaml"))

            self.assertEqual(config["minibwa_params"], "-x lr")

    def test_metacat_options_reach_recovery_config(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = (
                f"GTDBTK_DATA_PATH=. CHECKM2DB=. EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover --assembly {ASSEMBLY} "
                f"-1 {FORWARD_READS} -2 {REVERSE_READS} "
                "--metacat-coverage-params='--mapq 15' "
                "--metacat-cluster-params='--min-cluster 10' "
                f"--output {tmpdir}/test --tmpdir {tmpdir} --dryrun "
            )
            extern.run(cmd)
            config = load_configfile(os.path.join(tmpdir, "test", "config.yaml"))
            self.assertEqual(config["metacat_options"], {
                "coverage": "--mapq 15", "seed": "", "cluster": "--min-cluster 10"})
            self.assertNotIn("metacat", config["skip_binners"])

    def test_metacat_runs_by_default_and_can_be_skipped(self):
        for extra, expect_skipped in (("", False), ("--skip-binners metacat", True)):
            with tempfile.TemporaryDirectory() as tmpdir:
                extern.run(
                    f"GTDBTK_DATA_PATH=. CHECKM2DB=. EGGNOG_DATA_DIR=. "
                    f"METABULI_DB_PATH=. SINGLEM_METAPACKAGE_PATH=. "
                    f"aviary recover --assembly {ASSEMBLY} -1 {FORWARD_READS} -2 {REVERSE_READS} "
                    f"{extra} --output {tmpdir}/test --tmpdir {tmpdir} --dryrun")
                config = load_configfile(os.path.join(tmpdir, "test", "config.yaml"))
                self.assertEqual("metacat" in config["skip_binners"], expect_skipped)

    def test_metacat_options_with_metacat_skipped_fail_clearly(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            result = subprocess.run(
                f"GTDBTK_DATA_PATH=. CHECKM2DB=. EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover --assembly {ASSEMBLY} -1 {FORWARD_READS} -2 {REVERSE_READS} "
                f"--skip-binners metacat --metacat-cluster-params='--min-cluster 10' "
                f"--output {tmpdir}/test --tmpdir {tmpdir} --dryrun",
                shell=True, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("MetaCAT options were given but MetaCAT is skipped", result.stdout + result.stderr)

    SHORT_READS = f"-1 {FORWARD_READS} -2 {REVERSE_READS}"
    LONG_READS = f"-l {os.path.join(path_to_data, 'pbsim.fq.gz')} --longread-type ont"

    def _metacat_commands(self, extra, reads=SHORT_READS):
        """The MetaCAT commands Snakemake would run, from a dry run that prints shell commands."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output = extern.run(
                f"GTDBTK_DATA_PATH=. CHECKM2DB=. EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover --assembly {ASSEMBLY} {reads} "
                f"{extra} --output {tmpdir}/test --tmpdir {tmpdir} --dryrun --snakemake-cmds ' -p'")
        return next(line for line in output.splitlines() if "MetaCAT coverage" in line)

    @staticmethod
    def _coverage_stage(command):
        return command[command.index("MetaCAT coverage"):command.index("MetaCAT seed")]

    def test_metacat_long_flag_only_for_long_read_only_runs(self):
        long_only = self._coverage_stage(self._metacat_commands("", self.LONG_READS))
        self.assertIn(" --long", long_only)
        short_only = self._coverage_stage(self._metacat_commands(""))
        self.assertNotIn("--long", short_only)
        hybrid = self._coverage_stage(self._metacat_commands("", f"{self.SHORT_READS} {self.LONG_READS}"))
        self.assertNotIn("--long", hybrid)

    def test_metacat_long_flag_is_not_duplicated_when_the_user_gives_it(self):
        for given in ("--long", "-l"):
            stage = self._coverage_stage(self._metacat_commands(
                f"--metacat-coverage-params='{given} --mapq 5'", self.LONG_READS))
            self.assertEqual(stage.split().count("--long") + stage.split().count("-l"), 1, stage)
            self.assertIn("--mapq 5", stage)

    def test_metacat_cpu_and_gpu_use_their_own_environment_and_engine(self):
        cpu = self._metacat_commands("")
        self.assertIn(" -e metacat bash", cpu)
        self.assertIn("--swdpgmm-engine cpu", cpu)
        gpu = self._metacat_commands("--request-gpu")
        self.assertIn(" -e metacat-gpu bash", gpu)
        self.assertIn("--swdpgmm-engine gpu", gpu)
        self.assertNotIn("--swdpgmm-engine cpu", gpu)

    def test_metacat_options_reach_the_config_through_complete(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            extern.run(
                f"GTDBTK_DATA_PATH=. CHECKM2DB=. EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. SINGLEM_METAPACKAGE_PATH=. "
                f"aviary complete {self.SHORT_READS} --metacat-cluster-params='--min-cluster 10' "
                f"--output {tmpdir}/test --tmpdir {tmpdir} --dryrun")
            config = load_configfile(os.path.join(tmpdir, "test", "config.yaml"))
            self.assertEqual(config["metacat_options"]["cluster"], "--min-cluster 10")
            self.assertNotIn("metacat", config["skip_binners"])

    def test_metacat_warns_about_one_coverage_mode_for_mixed_short_and_long_reads(self):
        def stderr_for(reads, extra=""):
            with tempfile.TemporaryDirectory() as tmpdir:
                return subprocess.run(
                    f"GTDBTK_DATA_PATH=. CHECKM2DB=. EGGNOG_DATA_DIR=. "
                    f"METABULI_DB_PATH=. SINGLEM_METAPACKAGE_PATH=. "
                    f"aviary recover --assembly {ASSEMBLY} {reads} {extra} "
                    f"--output {tmpdir}/test --tmpdir {tmpdir} --dryrun",
                    shell=True, capture_output=True, text=True).stderr
        warning = "MetaCAT uses one coverage mode"
        self.assertIn(warning, stderr_for(f"{self.SHORT_READS} {self.LONG_READS}"))
        self.assertNotIn(warning, stderr_for(self.SHORT_READS))
        self.assertNotIn(warning, stderr_for(f"{self.SHORT_READS} {self.LONG_READS}", "--skip-binners metacat"))

    def test_metacat_runs_all_three_stages_and_passes_options_to_each(self):
        command = self._metacat_commands(
            "--metacat-coverage-params='--mapq 15' --metacat-seed-params='--hmmsearch hmmsearch' "
            "--metacat-cluster-params='--min-cluster 10'")
        coverage, seed, cluster = (command.index(f"MetaCAT {stage}") for stage in ("coverage", "seed", "cluster"))
        self.assertLess(coverage, seed)
        self.assertLess(seed, cluster)
        self.assertIn("--mapq 15", command[coverage:seed])
        self.assertIn("--hmmsearch hmmsearch", command[seed:cluster])
        self.assertIn("--min-cluster 10", command[cluster:])
        self.assertIn("--swdpgmm-engine cpu", command[cluster:])
        self.assertIn("metacat_bins", command)

    def test_metacat_uses_aviarys_contig_and_bin_size_limits(self):
        # Like rosella, vamb, metabat and quickbin: --min-contig-size / --min-bin-size, not MetaCAT's own defaults.
        command = self._metacat_commands("--min-contig-size 2000 --min-bin-size 300000")
        coverage, seed, cluster = (command.index(f"MetaCAT {stage}") for stage in ("coverage", "seed", "cluster"))
        self.assertIn("--min-sequence-length 2000", command[coverage:seed])
        self.assertIn("--min-sequence-length 2000", command[cluster:])
        self.assertIn("--min-cluster 300000", command[cluster:])
        default = self._metacat_commands("")
        self.assertIn("--min-cluster 200000", default)
        self.assertIn("--min-sequence-length 1500", default)

    def test_user_metacat_options_come_after_aviarys_limits_so_they_win(self):
        command = self._metacat_commands("--metacat-cluster-params='--min-cluster 50000'")
        cluster = command[command.index("MetaCAT cluster"):]
        self.assertLess(cluster.index("--min-cluster 200000"), cluster.index("--min-cluster 50000"))

    def _recover_dryrun(self, extra="", print_commands=False, env="", short_reads=True):
        """Dry-run `aviary recover` and return (stdout, parsed config).

        With print_commands the output also has the shell command of every job.
        env is extra `NAME=value ` assignments placed before the command."""
        printing = " --snakemake-cmds ' -p'" if print_commands else ""
        with tempfile.TemporaryDirectory() as tmpdir:
            output = extern.run(
                f"{env}GTDBTK_DATA_PATH=. CHECKM2DB=. EGGNOG_DATA_DIR=. "
                f"METABULI_DB_PATH=. SINGLEM_METAPACKAGE_PATH=. "
                f"aviary recover --assembly {ASSEMBLY} "
                f"{f'-1 {FORWARD_READS} -2 {REVERSE_READS} ' if short_reads else ''}"
                f"{extra} --output {tmpdir}/test --tmpdir {tmpdir} --dryrun{printing}")
            config = load_configfile(os.path.join(tmpdir, "test", "config.yaml"))
        return output, config

    def test_refiner_defaults_to_dastool(self):
        output, config = self._recover_dryrun()
        self.assertEqual(config["refiner"], "dastool")
        self.assertRegex(output, r"(?m)^\s*das_tool\s+\d")
        self.assertNotRegex(output, r"(?m)^\s*binette\s+\d")

    def test_binette_refiner_replaces_das_tool_in_the_dag(self):
        output, config = self._recover_dryrun("--refiner binette")
        self.assertEqual(config["refiner"], "binette")
        self.assertRegex(output, r"(?m)^\s*binette\s+\d")
        self.assertNotRegex(output, r"(?m)^\s*das_tool\s+\d")
        # Scoring and the final Rosella pass are shared with DAS Tool.
        self.assertRegex(output, r"(?m)^\s*checkm_das_tool\s+\d")
        self.assertRegex(output, r"(?m)^\s*refine_dastool\s+\d")

    def test_das_tool_spelling_is_an_alias_for_the_default_refiner(self):
        for spelling in ("das_tool", "dastool", "DAS_Tool"):
            output, config = self._recover_dryrun(f"--refiner {spelling}")
            self.assertEqual(config["refiner"], "dastool", spelling)
            self.assertRegex(output, r"(?m)^\s*das_tool\s+\d")

    @staticmethod
    def _shell_commands(output, script):
        """Every printed shell command that runs `script`, each up to its --log argument."""
        import re
        commands = [m.group(0) for m in re.finditer(rf"{re.escape(script)}.*?--log", output, re.S)]
        assert commands, f"no printed command for {script}"
        return commands

    def _shell_command(self, output, script):
        return self._shell_commands(output, script)[0]

    def _final_refinery_command(self, output):
        """The Rosella refinery run on the refiner's output (the others run once per binner)."""
        (command,) = [c for c in self._shell_commands(output, "rosella_refine.py")
                      if "--final-refining True" in c]
        return command

    def test_binette_is_not_capped_at_its_default_maximum_bin_length(self):
        # DAS Tool has no upper limit; Binette's own default (10 Mb) would drop larger genomes.
        output, _ = self._recover_dryrun("--refiner binette", print_commands=True)
        command = self._shell_command(output, "binette.py")
        self.assertRegex(command, r"--max-length\s+1000000000\b")
        self.assertIn("--min-length 200000", command)
        self.assertIn("--max-contamination 15", command)

    def test_binette_completeness_gate_is_the_final_filter_so_no_unusable_bins_are_scored(self):
        # Binette skips the final Rosella refinement, so nothing can lift a bin over the final filter
        # afterwards; a lower gate would only score candidates that are then dropped.
        for flag, expected in (("", "50"), ("--min-completeness 62", "62"), ("--min-completeness 30", "30")):
            output, _ = self._recover_dryrun(f"--refiner binette {flag}", print_commands=True)
            command = self._shell_command(output, "binette.py")
            self.assertIn(f"--min-completeness {expected}", command, flag or "default")

    def test_binette_skips_the_rosella_refinement_but_still_finalises_the_bins(self):
        output, _ = self._recover_dryrun("--refiner binette", print_commands=True)
        self.assertIn("--max-iterations 0", self._final_refinery_command(output))
        # The per-binner refineries are not affected by the refiner choice.
        self.assertIn("--max-iterations 5", self._shell_command(output, "rosella_refine.py"))
        # ...while DAS Tool keeps the default 5 iterations on its output.
        output, _ = self._recover_dryrun("--refiner dastool", print_commands=True)
        self.assertIn("--max-iterations 5", self._final_refinery_command(output))

    # --- scgbinner ---

    def _binner_runs(self, output, binner):
        return bool(re.search(rf"(?m)^\s*{binner}\s+\d", output))

    def _recover_stderr(self, extra, env=""):
        """stderr of a dry-run `aviary recover` that is expected to succeed."""
        with tempfile.TemporaryDirectory() as tmpdir:
            result = subprocess.run(
                ["bash", "-o", "pipefail", "-c",
                 f"{env}GTDBTK_DATA_PATH=. CHECKM2DB=. EGGNOG_DATA_DIR=. METABULI_DB_PATH=. "
                 f"SINGLEM_METAPACKAGE_PATH=. aviary recover --assembly {ASSEMBLY} "
                 f"-1 {FORWARD_READS} -2 {REVERSE_READS} {extra} --output {tmpdir}/test "
                 f"--tmpdir {tmpdir} --dryrun"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.assertEqual(result.returncode, 0, result.stderr.decode())
            return result.stdout.decode(), result.stderr.decode()

    def test_gpu_capable_binners_all_unset_cuda_visible_devices_like_comebin_and_metacat(self):
        # The existing GPU-capable binners clear CUDA_VISIBLE_DEVICES before `pixi run`; so must the new ones.
        flags = ("--extra-binners comebin metacat scgbinner --request-gpu")
        output, _ = self._recover_dryrun(flags, print_commands=True)
        for binner in ("comebin", "metacat", "scgbinner"):
            (command,) = re.findall(rf"Shell command: ([^\n]*-e {binner}(?:-gpu)? [^\n]*)", output)[:1] or [None]
            self.assertIsNotNone(command, binner)
            self.assertRegex(command, r"unset CUDA_VISIBLE_DEVICES; .*pixi run", binner)

    def test_the_new_binners_are_opt_in(self):
        output, config = self._recover_dryrun()
        self.assertIn("scgbinner", config["skip_binners"])
        self.assertFalse(self._binner_runs(output, "scgbinner"))

    def test_scgbinner_feeds_both_refiners_and_picks_its_environment_by_device(self):
        for refiner, rule in (("dastool", "das_tool"), ("binette", "binette")):
            output, _ = self._recover_dryrun(f"--extra-binners scgbinner --refiner {refiner}")
            self.assertTrue(self._binner_runs(output, "scgbinner"), refiner)
            self.assertRegex(output, rf"(?m)^\s*{rule}\s+\d", refiner)
        output, _ = self._recover_dryrun("--extra-binners scgbinner", print_commands=True)
        self.assertRegex(output, r" -e scgbinner bash")
        self.assertNotRegex(output, r" -e scgbinner-gpu bash")
        output, _ = self._recover_dryrun("--extra-binners scgbinner --request-gpu", print_commands=True)
        self.assertRegex(output, r" -e scgbinner-gpu bash")

    def test_bam_based_new_binners_are_auto_skipped_without_a_bam_file(self):
        output, stderr = self._recover_stderr("--extra-binners scgbinner --short-read-mapper strobealign-aemb")
        self.assertIn("scgbinner", stderr)
        self.assertFalse(self._binner_runs(output, "scgbinner"))

    def test_every_pixi_environment_a_binner_rule_asks_for_exists(self):
        import tomllib
        root = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "aviary")
        with open(os.path.join(root, "pixi.toml"), "rb") as handle:
            environments = set(tomllib.load(handle)["environments"])
        for name in ("scgbinner", "scgbinner-gpu"):
            self.assertIn(name, environments)

    def test_no_binner_is_built_from_source(self):
        # A package built from git needs its whole environment installed just to solve the lock, which a
        # machine without a GPU cannot do for the GPU environments. Every binner must be a conda package
        # (or a prebuilt wheel).
        import tomllib
        root = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "aviary")
        with open(os.path.join(root, "pixi.toml"), "rb") as handle:
            features = tomllib.load(handle)["feature"]
        from_source = {name: pkg for name, feature in features.items()
                       for pkg, spec in feature.get("pypi-dependencies", {}).items()
                       if isinstance(spec, dict) and ("git" in spec or "path" in spec)}
        self.assertEqual(from_source, {})

    def _run_scgbinner_shell(self, finds_bins, flags=""):
        """Run SCGBinner's printed command in a scratch directory, with a stand-in SCGBinner.

        Returns (exit status, names in data/scgbinner_bins, log text)."""
        output, _ = self._recover_dryrun(f"--extra-binners scgbinner {flags}", print_commands=True)
        (command,) = re.findall(r"Shell command: ([^\n]*-e scgbinner [^\n]*)", output)
        # Drop the pixi activation and send the log somewhere that still exists after the dry run.
        command, activations = re.subn(r"pixi run [^;]*?-e scgbinner ", "", command)
        command, redirects = re.subn(r"> \S+ 2>&1", "> binner.log 2>&1", command)
        self.assertEqual((activations, redirects), (1, 1), command)

        result_dir = "data/scgbinner_bins/scgbinner_res/SCGBINNER_result"
        pipeline = f"mkdir -p {result_dir}\n"
        if finds_bins:
            pipeline += f"echo '>contig_1' > {result_dir}/bin.0.fa\n"
        with tempfile.TemporaryDirectory() as workdir:
            os.makedirs(os.path.join(workdir, "data", "binning_bams"))
            with open(os.path.join(workdir, "run_scgbinner.sh"), "w") as handle:
                handle.write(pipeline)
            # The rule asks python where SCGBinner is installed.
            python = os.path.join(workdir, "python")
            with open(python, "w") as handle:
                handle.write(f"#!/usr/bin/env bash\necho '{workdir}'\n")
            os.chmod(python, 0o755)
            status = subprocess.run(
                ["bash", "-c", command], cwd=workdir,
                env={**os.environ, "PATH": f"{workdir}{os.pathsep}{os.environ['PATH']}"}).returncode
            written = set(os.listdir(os.path.join(workdir, "data", "scgbinner_bins")))
            with open(os.path.join(workdir, "binner.log")) as handle:
                log = handle.read()
        return status, written, log

    def test_scgbinner_with_bins_is_marked_really_done(self):
        status, written, log = self._run_scgbinner_shell(finds_bins=True)
        self.assertEqual(status, 0, log)
        self.assertLessEqual({"bin.0.fna", "done", "really_done"}, written)

    def test_scgbinner_without_bins_is_not_marked_really_done_and_aviary_carries_on(self):
        status, written, log = self._run_scgbinner_shell(finds_bins=False)
        self.assertEqual(status, 0, log)
        self.assertIn("done", written)
        self.assertNotIn("really_done", written)
        self.assertRegex(log, r"ERROR: scgbinner .*produced no \.fna bins")

    def test_scgbinner_without_bins_fails_the_job_under_strict(self):
        status, written, log = self._run_scgbinner_shell(finds_bins=False, flags="--strict")
        self.assertNotEqual(status, 0)
        self.assertFalse(written & {"done", "really_done"}, written)
        self.assertRegex(log, r"ERROR: scgbinner .*produced no \.fna bins")

    def test_scgbinner_comes_from_bioconda_with_the_libraries_it_does_not_declare(self):
        import tomllib
        root = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "aviary")
        with open(os.path.join(root, "pixi.toml"), "rb") as handle:
            feature = tomllib.load(handle)["feature"]["scgbinner"]
        self.assertIn("scgbinner", feature["dependencies"])
        self.assertNotIn("pypi-dependencies", feature)
        # SCGBinner imports these but its conda package does not depend on them.
        for needed in ("pytorch", "python-igraph", "ruamel.yaml"):
            self.assertIn(needed, feature["dependencies"], needed)

    def test_aviary_build_installs_nothing_that_needs_a_gpu(self):
        # `aviary build` installs every environment not ending in -gpu in one `pixi install`, which fails
        # on a machine without a GPU if any of them only exists for a CUDA platform.
        import tomllib
        root = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "aviary")
        with open(os.path.join(root, "pixi.toml"), "rb") as handle:
            manifest = tomllib.load(handle)
        needs_gpu = []
        for name, features in manifest["environments"].items():
            platforms = [manifest["feature"][feature].get("platforms") for feature in features]
            if not name.endswith("-gpu") and any(p and all("cuda" in entry for entry in p) for p in platforms):
                needs_gpu.append(name)
        self.assertEqual(needs_gpu, [])

    def test_naming_an_extra_binner_twice_is_harmless(self):
        for extra in ("scgbinner scgbinner", "maxbin maxbin2", "concoct concoct"):
            output, config = self._recover_dryrun(f"--extra-binners {extra}")
            name = extra.split()[0].replace("maxbin", "maxbin2")
            self.assertNotIn(name, config["skip_binners"], extra)

    # --- --method quick|normal|exhaustive ---
    METABAT1 = {"metabat_sens", "metabat_ssens", "metabat_spec", "metabat_sspec"}
    QUICK_RUNS = {"quickbin", "metabat2", "metabat_sspec", "vamb", "metacat"}
    NORMAL_RUNS = QUICK_RUNS | {"maxbin2", "semibin"}
    EXHAUSTIVE_RUNS = NORMAL_RUNS | {"rosella", "scgbinner"}

    def _binners_in_dag(self, output):
        names = ("quickbin", "metabat2", "metacat", "maxbin2", "semibin", "rosella", "vamb",
                 "taxvamb", "concoct", "scgbinner", "comebin", *self.METABAT1)
        return {n for n in names if self._binner_runs(output, n)}

    def test_no_method_keeps_the_default_binners(self):
        output, config = self._recover_dryrun()
        self.assertEqual(self._binners_in_dag(output),
                         {"metabat2", "metacat", "semibin", "rosella", "vamb"} | self.METABAT1)
        self.assertFalse(config["request_gpu"])

    def test_method_quick_runs_the_fast_complementary_binners(self):
        output, config = self._recover_dryrun("--method quick")
        self.assertEqual(self._binners_in_dag(output), self.QUICK_RUNS)
        self.assertFalse(config["request_gpu"])

    def test_method_normal_adds_maxbin2_semibin_and_metacat(self):
        output, _ = self._recover_dryrun("--method normal")
        self.assertEqual(self._binners_in_dag(output), self.NORMAL_RUNS)

    def test_method_exhaustive_adds_rosella_and_scgbinner(self):
        output, _ = self._recover_dryrun("--method exhaustive")
        self.assertEqual(self._binners_in_dag(output), self.EXHAUSTIVE_RUNS)

    def test_there_are_no_gpu_methods(self):
        for name in ("quick-gpu", "normal-gpu", "exhaustive-gpu"):
            with self.assertRaises(extern.ExternCalledProcessError, msg=name):
                self._recover_dryrun(f"--method {name}")

    def test_extra_and_skip_binners_override_the_method(self):
        output, _ = self._recover_dryrun("--method quick --extra-binners metacat --skip-binners quickbin")
        self.assertEqual(self._binners_in_dag(output), (self.QUICK_RUNS - {"quickbin"}) | {"metacat"})

    def test_a_method_can_have_binners_dropped_and_default_ones_added_back(self):
        output, _ = self._recover_dryrun(
            "--method exhaustive --skip-binners scgbinner")
        self.assertEqual(self._binners_in_dag(output), self.EXHAUSTIVE_RUNS - {"scgbinner"})
        output, _ = self._recover_dryrun("--method quick --extra-binners semibin metabat1 rosella")
        self.assertEqual(self._binners_in_dag(output), self.QUICK_RUNS | self.METABAT1 | {"semibin", "rosella"})

    def test_skip_wins_when_a_binner_is_both_added_and_skipped(self):
        _, config = self._recover_dryrun("--method quick --extra-binners rosella --skip-binners rosella")
        self.assertIn("rosella", config["skip_binners"])

    def test_method_does_not_choose_the_refiner(self):
        for method in ("quick", "exhaustive"):
            _, config = self._recover_dryrun(f"--method {method}")
            self.assertEqual(config["refiner"], "dastool", method)

    # Binners with a GPU environment of their own. The others (quickbin, metabat, vamb, maxbin2, rosella)
    # have none and always run on CPU.
    GPU_ENVIRONMENTS = {
        "quick": {"metacat-gpu"},
        "normal": {"semibin-gpu", "metacat-gpu"},
        "exhaustive": {"semibin-gpu", "metacat-gpu", "scgbinner-gpu"},
    }

    def test_request_gpu_keeps_each_methods_binners_and_only_swaps_those_with_a_gpu_version(self):
        for method, gpu_environments in self.GPU_ENVIRONMENTS.items():
            flags = f"--method {method}"
            cpu_output, cpu_config = self._recover_dryrun(flags, print_commands=True)
            gpu_output, gpu_config = self._recover_dryrun(f"{flags} --request-gpu", print_commands=True)
            self.assertEqual(self._binners_in_dag(gpu_output), self._binners_in_dag(cpu_output), method)
            self.assertEqual(gpu_config["skip_binners"], cpu_config["skip_binners"], method)
            self.assertTrue(gpu_config["request_gpu"], method)
            self.assertEqual(set(re.findall(r" -e ([\w-]+-gpu) ", cpu_output)), set(), method)
            self.assertEqual(set(re.findall(r" -e ([\w-]+-gpu) ", gpu_output)), gpu_environments, method)

    def test_request_gpu_leaves_binners_without_a_gpu_version_on_their_cpu_environment(self):
        output, _ = self._recover_dryrun(
            "--method exhaustive --request-gpu", print_commands=True)
        for binner in ("quickbin", "metabat2", "vamb", "maxbin2", "rosella"):
            self.assertNotRegex(output, rf" -e {binner}-gpu ", binner)
        self.assertRegex(output, r" -e vamb bash")

    def test_unknown_refiner_fails_clearly(self):
        with self.assertRaises(extern.ExternCalledProcessError):
            self._recover_dryrun("--refiner notarefiner")




class MethodResolutionTests(unittest.TestCase):
    """Processor._resolve_method: which binners each --method preset runs."""
    QUICK = {"quickbin", "metabat2", "metabat_sspec", "vamb", "metacat"}
    NORMAL = QUICK | {"maxbin2", "semibin"}
    EXHAUSTIVE = NORMAL | {"rosella", "scgbinner"}

    @staticmethod
    def run_set(name):
        from aviary import ALL_BINNERS
        from aviary.modules.processor import Processor
        return set(ALL_BINNERS) - set(Processor._resolve_method(name))

    def test_the_only_methods_are_quick_normal_and_exhaustive(self):
        from aviary import BINNER_METHODS
        self.assertEqual(set(BINNER_METHODS), {"quick", "normal", "exhaustive"})

    def test_each_method_runs_exactly_its_binners(self):
        self.assertEqual(self.run_set("quick"), self.QUICK)
        self.assertEqual(self.run_set("normal"), self.NORMAL)
        self.assertEqual(self.run_set("exhaustive"), self.EXHAUSTIVE)

    def test_untested_binners_are_in_no_method(self):
        for name in ("quick", "normal", "exhaustive"):
            self.assertFalse(self.run_set(name) & {"comebin", "completebin"}, name)

    def test_no_method_changes_nothing(self):
        from aviary.modules.processor import Processor
        self.assertIsNone(Processor._resolve_method(None))


# --- refiner helpers shared by das_tool.py and binette.py (stdlib only) ---
sys.path.insert(
    0,
    os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "aviary", "modules", "binning", "scripts"),
)

import binette  # noqa: E402
from refiner_inputs import (  # noqa: E402
    BinnerOutput,
    fasta_to_contig2bin,
    selected_binners,
    write_contig2bin_tables,
)


EVERY_BINNER = [
    "concoct", "maxbin2", "vamb", "comebin", "taxvamb", "quickbin", "metacat",
    "scgbinner", "rosella", "semibin", "metabat_sspec",
    "metabat_ssens", "metabat_sens", "metabat_spec", "metabat2",
]


def all_but(*kept):
    """A skip list that skips every binner except ``kept``."""
    return [name for name in EVERY_BINNER if name not in kept]


class SelectedBinnersTests(unittest.TestCase):
    def test_skipping_everything_leaves_nothing(self):
        self.assertEqual(selected_binners(EVERY_BINNER), [])

    def test_unrefined_binner_directory_extension_and_table(self):
        self.assertEqual(selected_binners(all_but("vamb")),
                         [("vamb_bins/bins/", "fna", "data/vamb_bins.tsv")])

    def test_flat_fna_binners_are_found_in_their_own_directory(self):
        self.assertEqual(selected_binners(all_but("scgbinner")),
                         [("scgbinner_bins/", "fna", "data/scgbinner_bins.tsv")])

    def test_refined_binners_use_their_final_bins(self):
        self.assertEqual(selected_binners(all_but("rosella", "semibin")), [
            ("rosella_refined/final_bins/", "fna", "data/rosella_refined_bins.tsv"),
            ("semibin_refined/final_bins/", "fna", "data/semibin_refined_bins.tsv"),
        ])

    def test_comebin_and_metabat_variants(self):
        binners = selected_binners(all_but("comebin", "metabat_sspec"))
        self.assertIn(("comebin_bins/comebin_res/comebin_res_bins/", "fa", "data/comebin_bins.tsv"), binners)
        self.assertIn(("metabat_bins_sspec", "fa", "data/metabat_sspec_bins.tsv"), binners)


class DasToolOrderRegressionTests(unittest.TestCase):
    def test_nothing_skipped_keeps_the_original_das_tool_order(self):
        # The order DAS Tool's -i list had before the helpers were shared; a change here changes DAS Tool input order.
        self.assertEqual(
            [b.table for b in selected_binners([])],
            [
                "data/concoct_bins.tsv", "data/maxbin2_bins.tsv", "data/vamb_bins.tsv",
                "data/comebin_bins.tsv", "data/taxvamb_bins.tsv", "data/quickbin_bins.tsv",
                "data/metacat_bins.tsv", "data/scgbinner_bins.tsv",
                "data/rosella_refined_bins.tsv", "data/semibin_refined_bins.tsv",
                "data/metabat_sspec_bins.tsv", "data/metabat_ssens_bins.tsv",
                "data/metabat_sens_bins.tsv", "data/metabat_spec_bins.tsv",
                "data/metabat2_refined_bins.tsv",
            ],
        )

    def test_vamb_bins_sit_one_level_down(self):
        vamb = [b for b in selected_binners([]) if b.table == "data/vamb_bins.tsv"]
        self.assertEqual(vamb, [BinnerOutput("vamb_bins/bins/", "fna", "data/vamb_bins.tsv")])


class BinetteWrapperTests(unittest.TestCase):
    def setUp(self):
        # main() installs a root file handler via basicConfig(force=True); restore the original ones afterwards.
        root = logging.getLogger()
        original_handlers, original_level = root.handlers[:], root.level
        self.addCleanup(self._restore_logging, original_handlers, original_level)

    @staticmethod
    def _restore_logging(handlers, level):
        root = logging.getLogger()
        for handler in root.handlers[:]:
            if handler not in handlers:
                handler.close()
        root.handlers[:] = handlers
        root.setLevel(level)

    def _args(self, **overrides):
        values = dict(
            fasta="large_contigs.fasta", checkm2_db="/db/uniref100.KO.1.dmnd", threads=8,
            min_completeness=40, max_contamination=15, min_length=200000, max_length=1000000000,
            log="x.log",
        )
        values.update(overrides)
        return argparse.Namespace(**values)

    def test_command_passes_every_table_and_the_thresholds(self):
        command = binette.build_binette_command(self._args(), ["data/a.tsv", "data/b.tsv"])
        self.assertEqual(command[0], "binette")
        tables = command.index("--contig2bin_tables")
        self.assertEqual(command[tables + 1:tables + 3], ["data/a.tsv", "data/b.tsv"])
        for flag, value in (
            ("--contigs", "large_contigs.fasta"), ("--checkm2_db", "/db/uniref100.KO.1.dmnd"),
            ("--threads", "8"), ("--min_completeness", "40"), ("--max_contamination", "15"),
            ("--min_length", "200000"), ("--max_length", "1000000000"),
            ("--outdir", "data/binette_bins_pre_refine"),
            ("--prefix", "binette"),
        ):
            self.assertEqual(command[command.index(flag) + 1], value, flag)

    def test_database_directory_with_one_dmnd_resolves_to_that_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            dmnd = os.path.join(tmp, "uniref100.KO.1.dmnd")
            open(dmnd, "w").close()
            open(os.path.join(tmp, "README"), "w").close()
            self.assertEqual(binette.resolve_checkm2_db(tmp), dmnd)
            self.assertEqual(binette.resolve_checkm2_db(dmnd), dmnd)

    def test_database_directory_without_exactly_one_dmnd_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(binette.resolve_checkm2_db(tmp))
            for name in ("a.dmnd", "b.dmnd"):
                open(os.path.join(tmp, name), "w").close()
            self.assertIsNone(binette.resolve_checkm2_db(tmp))
        self.assertIsNone(binette.resolve_checkm2_db("/nonexistent/db"))

    def test_main_rejects_a_database_that_is_not_a_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            argv = ["binette.py", "--skip-binners", "none", "--fasta", "f.fa", "--checkm2-db", tmp,
                    "--threads", "1", "--min-completeness", "40", "--max-contamination", "15",
                    "--min-length", "1", "--max-length", "1000000000", "--log", os.path.join(tmp, "log")]
            with mock.patch.object(sys, "argv", argv):
                self.assertEqual(binette.main(), 1)
            with open(os.path.join(tmp, "log")) as log:
                self.assertIn("exactly one .dmnd", log.read())

    def test_main_reports_no_bins_in_the_phrase_aviary_matches_on(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = os.path.join(tmp, "db.dmnd")
            open(db, "w").close()
            log = os.path.join(tmp, "log")
            argv = ["binette.py", "--skip-binners", "none", "--fasta", "f.fa", "--checkm2-db", db,
                    "--threads", "1", "--min-completeness", "40", "--max-contamination", "15",
                    "--min-length", "1", "--max-length", "1000000000", "--log", log]
            cwd = os.getcwd()
            os.chdir(tmp)  # no data/ directory: every binner produced nothing
            try:
                with mock.patch.object(sys, "argv", argv):
                    self.assertEqual(binette.main(), 1)
            finally:
                os.chdir(cwd)
            with open(log) as f:
                self.assertIn("No bins were found, so ", f.read())


class FastaToContig2BinTests(unittest.TestCase):
    def _write(self, folder, name, text):
        with open(os.path.join(folder, name), "w") as f:
            f.write(text)

    def test_maps_each_contig_to_its_bin_file_stem(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._write(tmp, "bin_1.fna", ">c1 some description\nACGT\n>c2\nGG\n")
            self._write(tmp, "bin_2.fna", ">c3\nAA\n")
            self._write(tmp, "ignored.txt", ">nope\nAA\n")
            self.assertEqual(
                fasta_to_contig2bin(tmp, "fna"),
                [("c1", "bin_1"), ("c2", "bin_1"), ("c3", "bin_2")],
            )

    def test_metabat2_headers_keep_only_the_contig_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._write(tmp, "bin.1.fa", ">NODE_1\ttotal_depth=12.3\tsample_depths=1,2\nACGT\n")
            self.assertEqual(fasta_to_contig2bin(tmp, "fa"), [("NODE_1", "bin.1")])

    def test_missing_directory_yields_no_pairs(self):
        self.assertEqual(fasta_to_contig2bin("/nonexistent/dir", "fa"), [])


class WriteContig2BinTablesTests(unittest.TestCase):
    def test_empty_tables_are_dropped_and_non_empty_returned(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "data", "good"))
            with open(os.path.join(tmp, "data", "good", "b1.fna"), "w") as f:
                f.write(">c1\nACGT\n")
            os.makedirs(os.path.join(tmp, "data", "empty"))
            cwd = os.getcwd()
            os.chdir(tmp)
            try:
                tables = write_contig2bin_tables(
                    [BinnerOutput("good", "fna", "data/good.tsv"), BinnerOutput("empty", "fna", "data/empty.tsv")],
                    assembly_fasta=None,
                )
            finally:
                os.chdir(cwd)
            self.assertEqual(tables, ["data/good.tsv"])


if __name__ == "__main__":
    unittest.main()
