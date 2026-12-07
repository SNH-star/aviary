#!/usr/bin/env python3

import gzip
import unittest
import os
import tempfile
import importlib.util
from pathlib import Path
from unittest import mock
import extern

path_to_data = os.path.join(os.path.dirname(os.path.realpath(__file__)),'data')

FORWARD_READS = os.path.join(path_to_data, "wgsim.1.fq.gz")
REVERSE_READS = os.path.join(path_to_data, "wgsim.2.fq.gz")
LONG_READS = os.path.join(path_to_data, "pbsim.fq.gz")

class Tests(unittest.TestCase):
    def run_dryrun(self, extra_args, tmpdir):
        cmd = (
            f"GTDBTK_DATA_PATH=. "
            f"CHECKM2DB=. "
            f"EGGNOG_DATA_DIR=. "
            f"METABULI_DB_PATH=. "
            f"SINGLEM_METAPACKAGE_PATH=. "
            f"aviary assemble "
            f"{extra_args} "
            f"--output {tmpdir}/test "
            f"--dryrun --tmpdir {tmpdir} "
            #f"--snakemake-cmds \" --quiet\" "
        )
        return extern.run(cmd)
    def test_assemble_simple_inputs(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            output = self.run_dryrun(
                f"-1 {FORWARD_READS} -2 {REVERSE_READS}",
                tmpdir,
            )

            # General
            self.assertTrue("complete_assembly " not in output)
            self.assertTrue("complete_assembly_with_qc" in output)

            # Short-read
            self.assertTrue("assemble_short_reads" in output)
            self.assertTrue("complete_qc_short" in output)
            self.assertTrue("move_spades_assembly" in output)

            # Long-read
            self.assertTrue("long_read_assembly" not in output)
            self.assertTrue("polish_metagenome_flye" not in output)
            self.assertTrue("combine_long_only" not in output)
            self.assertTrue("skip_unicycler " not in output)
            self.assertTrue("skip_unicycler_with_qc" not in output)
            self.assertTrue("complete_qc_long" not in output)

            # Hybrid assembly
            self.assertTrue("generate_pilon_sort" not in output)
            self.assertTrue("polish_meta_pilon" not in output)
            self.assertTrue("polish_meta_racon_ill" not in output)
            self.assertTrue("get_high_cov_contigs" not in output)
            self.assertTrue("filter_illumina_assembly" not in output)
            self.assertTrue("\nspades_assembly " not in output)
            self.assertTrue("spades_assembly_coverage" not in output)
            self.assertTrue("metabat_binning_short" not in output)
            self.assertTrue("map_long_mega" not in output)
            self.assertTrue("pool_reads" not in output)
            self.assertTrue("get_read_pools" not in output)
            self.assertTrue("assemble_pools" not in output)
            self.assertTrue("combine_assemblies" not in output)
            self.assertTrue("reset_to_spades_assembly" not in output)
            self.assertTrue("remove_final_contigs" not in output)
            self.assertTrue("complete_qc_all" not in output)

            # QC
            self.assertTrue("qc_short_reads" in output)
            self.assertTrue("qc_long_reads" not in output)
            self.assertTrue("rastqc " in output)
            self.assertTrue("rastqc_long" not in output)
            self.assertTrue("nanoplot" not in output)
            self.assertTrue("metaquast" not in output)

    def test_assemble_simple_inputs_skip_qc(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            output = self.run_dryrun(
                f"-1 {FORWARD_READS} -2 {REVERSE_READS} --skip-qc",
                tmpdir,
            )

            # General
            self.assertTrue("complete_assembly " not in output)
            self.assertTrue("complete_assembly_with_qc" in output)

            # Short-read
            self.assertTrue("assemble_short_reads" in output)
            self.assertTrue("complete_qc_short" in output)
            self.assertTrue("move_spades_assembly" in output)

            # Long-read
            self.assertTrue("long_read_assembly" not in output)
            self.assertTrue("polish_metagenome_flye" not in output)
            self.assertTrue("combine_long_only" not in output)
            self.assertTrue("skip_unicycler " not in output)
            self.assertTrue("skip_unicycler_with_qc" not in output)
            self.assertTrue("complete_qc_long" not in output)

            # Hybrid assembly
            self.assertTrue("generate_pilon_sort" not in output)
            self.assertTrue("polish_meta_pilon" not in output)
            self.assertTrue("polish_meta_racon_ill" not in output)
            self.assertTrue("get_high_cov_contigs" not in output)
            self.assertTrue("filter_illumina_assembly" not in output)
            self.assertTrue("\nspades_assembly " not in output)
            self.assertTrue("spades_assembly_coverage" not in output)
            self.assertTrue("metabat_binning_short" not in output)
            self.assertTrue("map_long_mega" not in output)
            self.assertTrue("pool_reads" not in output)
            self.assertTrue("get_read_pools" not in output)
            self.assertTrue("assemble_pools" not in output)
            self.assertTrue("combine_assemblies" not in output)
            self.assertTrue("reset_to_spades_assembly" not in output)
            self.assertTrue("remove_final_contigs" not in output)
            self.assertTrue("complete_qc_all" not in output)

            # QC
            self.assertTrue("qc_short_reads" not in output)
            self.assertTrue("qc_long_reads" not in output)
            self.assertTrue("rastqc " in output)
            self.assertTrue("rastqc_long" not in output)
            self.assertTrue("nanoplot" not in output)
            self.assertTrue("metaquast" not in output)

    def test_assemble_hybrid(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            output = self.run_dryrun(
                f"-1 {FORWARD_READS} -2 {REVERSE_READS} -l {LONG_READS} "
                f"--longread-type ont",
                tmpdir,
            )
            print(output)

            # General
            self.assertTrue("complete_assembly " not in output)
            self.assertTrue("complete_assembly_with_qc" in output)

            # Short-read
            self.assertTrue("assemble_short_reads" not in output)
            self.assertTrue("complete_qc_short" not in output)
            self.assertTrue("move_spades_assembly" not in output)

            # Long-read
            self.assertTrue("long_read_assembly" in output)
            self.assertTrue("polish_metagenome_flye" in output)
            self.assertTrue("combine_long_only" not in output)
            self.assertTrue("skip_unicycler " not in output)
            self.assertTrue("skip_unicycler_with_qc" in output)
            self.assertTrue("complete_qc_long" not in output)

            # Hybrid assembly
            self.assertTrue("generate_pilon_sort" in output)
            self.assertTrue("polish_meta_pilon" in output)
            self.assertTrue("polish_meta_racon_ill" in output)
            self.assertTrue("get_high_cov_contigs" in output)
            self.assertTrue("filter_illumina_assembly" in output)
            self.assertTrue("\nspades_assembly " in output)
            self.assertTrue("spades_assembly_coverage" not in output)
            self.assertTrue("metabat_binning_short" not in output)
            self.assertTrue("map_long_mega" not in output)
            self.assertTrue("pool_reads" not in output)
            self.assertTrue("get_read_pools" not in output)
            self.assertTrue("assemble_pools" not in output)
            self.assertTrue("combine_assemblies" not in output)
            self.assertTrue("reset_to_spades_assembly" not in output)
            self.assertTrue("remove_final_contigs" not in output)
            self.assertTrue("complete_qc_all" in output)

            # QC
            self.assertTrue("qc_short_reads" in output)
            self.assertTrue("qc_long_reads" in output)
            self.assertTrue("rastqc " in output)
            self.assertTrue("rastqc_long" in output)
            self.assertTrue("nanoplot" in output)
            self.assertTrue("metaquast" not in output)

    def test_assemble_hybrid_skip_qc(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            output = self.run_dryrun(
                f"-1 {FORWARD_READS} -2 {REVERSE_READS} -l {LONG_READS} "
                f"--longread-type ont --skip-qc",
                tmpdir,
            )

            # General
            self.assertTrue("complete_assembly " not in output)
            self.assertTrue("complete_assembly_with_qc" in output)

            # Short-read
            self.assertTrue("assemble_short_reads" not in output)
            self.assertTrue("complete_qc_short" not in output)
            self.assertTrue("move_spades_assembly" not in output)

            # Long-read
            self.assertTrue("long_read_assembly" in output)
            self.assertTrue("polish_metagenome_flye" in output)
            self.assertTrue("combine_long_only" not in output)
            self.assertTrue("skip_unicycler " not in output)
            self.assertTrue("skip_unicycler_with_qc" in output)
            self.assertTrue("complete_qc_long" not in output)

            # Hybrid assembly
            self.assertTrue("generate_pilon_sort" in output)
            self.assertTrue("polish_meta_pilon" in output)
            self.assertTrue("polish_meta_racon_ill" in output)
            self.assertTrue("get_high_cov_contigs" in output)
            self.assertTrue("filter_illumina_assembly" in output)
            self.assertTrue("\nspades_assembly " in output)
            self.assertTrue("spades_assembly_coverage" not in output)
            self.assertTrue("metabat_binning_short" not in output)
            self.assertTrue("map_long_mega" not in output)
            self.assertTrue("pool_reads" not in output)
            self.assertTrue("get_read_pools" not in output)
            self.assertTrue("assemble_pools" not in output)
            self.assertTrue("combine_assemblies" not in output)
            self.assertTrue("reset_to_spades_assembly" not in output)
            self.assertTrue("remove_final_contigs" not in output)
            self.assertTrue("complete_qc_all" in output)

            # QC
            self.assertTrue("qc_short_reads" not in output)
            # Currently --skip-qc does not skip long read QC
            self.assertTrue("qc_long_reads" in output)
            self.assertTrue("rastqc " in output)
            self.assertTrue("rastqc_long" in output)
            self.assertTrue("nanoplot" in output)
            self.assertTrue("metaquast" not in output)

    def test_assemble_long_reads(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            output = self.run_dryrun(
                f"-l {LONG_READS} --longread-type ont",
                tmpdir,
            )

            # General
            self.assertTrue("complete_assembly " not in output)
            self.assertTrue("complete_assembly_with_qc" in output)

            # Short-read
            self.assertTrue("assemble_short_reads" not in output)
            self.assertTrue("complete_qc_short" not in output)
            self.assertTrue("move_spades_assembly" not in output)

            # Long-read
            self.assertTrue("long_read_assembly" in output)
            self.assertTrue("polish_metagenome_flye" in output)
            self.assertTrue("combine_long_only" in output)
            self.assertTrue("skip_unicycler " not in output)
            self.assertTrue("skip_unicycler_with_qc" not in output)
            self.assertTrue("complete_qc_long" in output)

            # Hybrid assembly
            self.assertTrue("generate_pilon_sort" not in output)
            self.assertTrue("polish_meta_pilon" not in output)
            self.assertTrue("polish_meta_racon_ill" not in output)
            self.assertTrue("get_high_cov_contigs" not in output)
            self.assertTrue("filter_illumina_assembly" not in output)
            self.assertTrue("\nspades_assembly " not in output)
            self.assertTrue("spades_assembly_coverage" not in output)
            self.assertTrue("metabat_binning_short" not in output)
            self.assertTrue("map_long_mega" not in output)
            self.assertTrue("pool_reads" not in output)
            self.assertTrue("get_read_pools" not in output)
            self.assertTrue("assemble_pools" not in output)
            self.assertTrue("combine_assemblies" not in output)
            self.assertTrue("reset_to_spades_assembly" not in output)
            self.assertTrue("remove_final_contigs" not in output)
            self.assertTrue("complete_qc_all" not in output)

            # QC
            self.assertTrue("qc_short_reads" not in output)
            self.assertTrue("qc_long_reads" in output)
            self.assertTrue("rastqc " not in output)
            self.assertTrue("rastqc_long" in output)
            self.assertTrue("nanoplot" in output)
            self.assertTrue("metaquast" not in output)

    def test_assemble_long_reads_skip_qc(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            output = self.run_dryrun(
                f"-l {LONG_READS} --longread-type ont --skip-qc",
                tmpdir,
            )

            # General
            self.assertTrue("complete_assembly " not in output)
            self.assertTrue("complete_assembly_with_qc" in output)

            # Short-read
            self.assertTrue("assemble_short_reads" not in output)
            self.assertTrue("complete_qc_short" not in output)
            self.assertTrue("move_spades_assembly" not in output)

            # Long-read
            # self.assertTrue("qc_long_reads" not in output) # This is present, but the script doesn't actually do any qc
            self.assertTrue("long_read_assembly" in output)
            self.assertTrue("polish_metagenome_flye" in output)
            self.assertTrue("combine_long_only" in output)
            self.assertTrue("skip_unicycler " not in output)
            self.assertTrue("skip_unicycler_with_qc" not in output)
            self.assertTrue("complete_qc_long" in output)

            # Hybrid assembly
            self.assertTrue("generate_pilon_sort" not in output)
            self.assertTrue("polish_meta_pilon" not in output)
            self.assertTrue("polish_meta_racon_ill" not in output)
            self.assertTrue("get_high_cov_contigs" not in output)
            self.assertTrue("filter_illumina_assembly" not in output)
            self.assertTrue("\nspades_assembly " not in output)
            self.assertTrue("spades_assembly_coverage" not in output)
            self.assertTrue("metabat_binning_short" not in output)
            self.assertTrue("map_long_mega" not in output)
            self.assertTrue("pool_reads" not in output)
            self.assertTrue("get_read_pools" not in output)
            self.assertTrue("assemble_pools" not in output)
            self.assertTrue("combine_assemblies" not in output)
            self.assertTrue("reset_to_spades_assembly" not in output)
            self.assertTrue("remove_final_contigs" not in output)
            self.assertTrue("complete_qc_all" not in output)

            # QC
            self.assertTrue("qc_short_reads" not in output)
            # Currently --skip-qc does not skip long read QC
            self.assertTrue("qc_long_reads" in output)
            self.assertTrue("rastqc " not in output)
            self.assertTrue("rastqc_long" in output)
            self.assertTrue("nanoplot" in output)
            self.assertTrue("metaquast" not in output)

    def test_assemble_long_reads_flye(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            output = self.run_dryrun(
                f"-l {LONG_READS} --longread-type ont --long-read-assembler flye",
                tmpdir,
            )

            self.assertTrue("long_read_assembly" in output)
            self.assertTrue("logs/flye_assembly.log" in output)
            self.assertTrue("logs/myloasm_assembly.log" not in output)

    def test_assemble_long_reads_myloasm(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            output = self.run_dryrun(
                f"-l {LONG_READS} --longread-type ont --long-read-assembler myloasm",
                tmpdir,
            )

            self.assertTrue("long_read_assembly" in output)
            self.assertTrue("logs/myloasm_assembly.log" in output)
            self.assertTrue("logs/flye_assembly.log" not in output)

    def test_assemble_long_reads_metamdbg(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            output = self.run_dryrun(
                f"-l {LONG_READS} --longread-type ont --long-read-assembler metamdbg",
                tmpdir,
            )

            self.assertTrue("long_read_assembly" in output)
            self.assertTrue("logs/metamdbg_assembly.log" in output)
            self.assertTrue("logs/flye_assembly.log" not in output)
            self.assertTrue("logs/myloasm_assembly.log" not in output)

    def test_metamdbg_is_written_to_config(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            self.run_dryrun(f"-l {LONG_READS} --longread-type hifi --long-read-assembler metamdbg", tmpdir)
            with open(f"{tmpdir}/test/config.yaml") as config:
                self.assertIn("long_read_assembler: metamdbg", config.read())

    def test_metamdbg_accepts_every_long_read_type_like_myloasm(self):
        # The same starting point must not behave differently between the assemblers.
        for read_type in ("ont", "ont_hq", "rs", "sq", "ccs", "hifi"):
            for assembler in ("myloasm", "metamdbg"):
                with tempfile.TemporaryDirectory() as tmpdir:
                    self.run_dryrun(
                        f"-l {LONG_READS} --longread-type {read_type} --long-read-assembler {assembler}", tmpdir)

    def test_myloasm_kmc_is_rejected_for_metamdbg(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaises(extern.ExternCalledProcessError):
                self.run_dryrun(
                    f"-l {LONG_READS} --longread-type ont --long-read-assembler metamdbg --myloasm-kmc", tmpdir)

    def test_myloasm_kmc_is_written_to_config(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            self.run_dryrun(f"-l {LONG_READS} --longread-type ont --myloasm-kmc --myloasm-kmc-ram 8", tmpdir)
            with open(f"{tmpdir}/test/config.yaml") as config:
                text = config.read()
            self.assertIn("myloasm_kmc: true", text)
            self.assertIn("myloasm_kmc_ram: 8", text)

    def test_myloasm_kmc_is_rejected_for_flye(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaises(extern.ExternCalledProcessError):
                self.run_dryrun(
                    f"-l {LONG_READS} --longread-type ont --long-read-assembler flye --myloasm-kmc", tmpdir)


class TestAssemblersShareTheSameWorkflow(unittest.TestCase):
    """Only the assembler may differ: every other step, and the whole config, must be identical."""

    ASSEMBLERS = ("myloasm", "flye", "metamdbg")
    SCENARIOS = {
        "assemble long reads": ("assemble", f"-l {LONG_READS} --longread-type ont"),
        "assemble hybrid": ("assemble", f"-1 {FORWARD_READS} -2 {REVERSE_READS} -l {LONG_READS} --longread-type ont"),
        "assemble hybrid skip-qc": (
            "assemble", f"-1 {FORWARD_READS} -2 {REVERSE_READS} -l {LONG_READS} --longread-type ont --skip-qc"),
        "complete long reads": ("complete", f"-l {LONG_READS} --longread-type ont"),
        "complete hybrid": ("complete", f"-1 {FORWARD_READS} -2 {REVERSE_READS} -l {LONG_READS} --longread-type ont"),
    }

    @staticmethod
    def _jobs(output):
        """The rule -> count table that Snakemake prints under 'Job stats'."""
        import re
        table = output.split("Job stats:", 1)[1]
        return {m.group(1): int(m.group(2))
                for m in re.finditer(r"(?m)^(\w+)\s+(\d+)\s*$", table.split("\n\n", 1)[0])}

    def _dryrun(self, subcommand, extra, assembler):
        from snakemake.common.configfile import load_configfile
        with tempfile.TemporaryDirectory() as tmpdir:
            output = extern.run(
                f"GTDBTK_DATA_PATH=. CHECKM2DB=. EGGNOG_DATA_DIR=. METABULI_DB_PATH=. SINGLEM_METAPACKAGE_PATH=. "
                f"aviary {subcommand} {extra} --long-read-assembler {assembler} "
                f"--output {tmpdir}/test --dryrun --tmpdir {tmpdir}")
            config = load_configfile(f"{tmpdir}/test/config.yaml")
            # The random temp directory this test passes in must not count as a difference.
            config = {key: str(value).replace(tmpdir, "<tmp>") for key, value in config.items()}
        return self._jobs(output), config

    def test_every_assembler_runs_the_same_downstream_steps_with_the_same_config(self):
        for name, (subcommand, extra) in self.SCENARIOS.items():
            runs = {a: self._dryrun(subcommand, extra, a) for a in self.ASSEMBLERS}
            reference_jobs, reference_config = runs["myloasm"]
            self.assertIn("long_read_assembly", reference_jobs, name)
            for assembler in ("flye", "metamdbg"):
                jobs, config = runs[assembler]
                self.assertEqual(jobs, reference_jobs, f"{name}: {assembler} changes the job set")
                self.assertEqual(
                    {k: v for k, v in config.items() if k != "long_read_assembler"},
                    {k: v for k, v in reference_config.items() if k != "long_read_assembler"},
                    f"{name}: {assembler} changes the config beyond the assembler name")


class TestRunMyloasmCommand(unittest.TestCase):
    """run_myloasm.py turns kmc_stranded_db into myloasm's own --kmc-stranded-db flag."""

    spec = importlib.util.spec_from_file_location(
        "run_myloasm", os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))),
                                    "aviary", "modules", "assembly", "scripts", "run_myloasm.py"))

    def _cmd(self, **kwargs):
        try:
            module = importlib.util.module_from_spec(self.spec)
            self.spec.loader.exec_module(module)
        except ImportError as error:  # Bio lives in the myloasm env
            self.skipTest(f"run_myloasm.py needs {error.name}")
        with tempfile.TemporaryDirectory() as tmpdir, \
                mock.patch.object(module.subprocess, "run") as run, \
                mock.patch.object(module, "write_assembly_info"):
            open(os.path.join(tmpdir, "assembly.fasta"), "w").close()
            module.run_myloasm("reads.fq.gz", tmpdir, "ont", 4, os.path.join(tmpdir, "log"), **kwargs)
            return run.call_args.args[0]

    def test_kmc_off_by_default(self):
        self.assertNotIn("--kmc-stranded-db", self._cmd())

    def test_kmc_stranded_db_passed(self):
        cmd = self._cmd(kmc_stranded_db="data/myloasm/kmc_counts")
        self.assertEqual(cmd[cmd.index("--kmc-stranded-db"):],
                          ["--kmc-stranded-db", "data/myloasm/kmc_counts"])


class TestRunMyloasmKmcCommand(unittest.TestCase):
    """run_myloasm_kmc.py turns tmp_dir/ram_gb into myloasm-kmc-v1's own flags."""

    spec = importlib.util.spec_from_file_location(
        "run_myloasm_kmc", os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))),
                                    "aviary", "modules", "assembly", "scripts", "run_myloasm_kmc.py"))

    def _cmd(self, **kwargs):
        module = importlib.util.module_from_spec(self.spec)
        self.spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as tmpdir, \
                mock.patch.object(module.subprocess, "run") as run:
            db_base = os.path.join(tmpdir, "counts")
            module.run_myloasm_kmc("reads.fq.gz", db_base, 4, os.path.join(tmpdir, "log"), **kwargs)
            return run.call_args.args[0]

    def test_ram_gb_omitted_by_default(self):
        self.assertNotIn("--ram-gb", self._cmd())

    def test_ram_gb_passed(self):
        cmd = self._cmd(ram_gb=8)
        self.assertEqual(cmd[cmd.index("--ram-gb"):cmd.index("--ram-gb") + 2], ["--ram-gb", "8"])

    def test_tmp_dir_created_and_passed(self):
        with tempfile.TemporaryDirectory() as parent:
            tmp_dir = os.path.join(parent, "does_not_exist_yet")
            cmd = self._cmd(tmp_dir=tmp_dir)
            self.assertEqual(cmd[cmd.index("--tmp-dir"):cmd.index("--tmp-dir") + 2],
                              ["--tmp-dir", tmp_dir])
            self.assertTrue(os.path.isdir(tmp_dir))

    def test_default_tmp_dir_falls_back_to_system_tmp(self):
        cmd = self._cmd()
        self.assertIn("--tmp-dir", cmd)


# --- run_metamdbg.py (stdlib only, so these run in any environment) ---
METAMDBG_SCRIPT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.realpath(__file__))),
    "aviary", "modules", "assembly", "scripts", "run_metamdbg.py")

_metamdbg_spec = importlib.util.spec_from_file_location("run_metamdbg", METAMDBG_SCRIPT)
metamdbg = importlib.util.module_from_spec(_metamdbg_spec)
_metamdbg_spec.loader.exec_module(metamdbg)

METAMDBG_CONTIGS = (
    ">ctg1 length=40 coverage=12 circular=yes\n"
    "ACGTACGTACGTACGTACGTACGTACGTACGTACGTACGT\n"
    ">ctg2 length=8 coverage=3 circular=no\n"
    "ACGTACGT\n"
)


def write_metamdbg_gz(path, text):
    with gzip.open(path, "wt") as handle:
        handle.write(text)


class TestBuildCommand(unittest.TestCase):
    def test_ont_reads_use_the_ont_flag(self):
        cmd = metamdbg.build_command("reads.fq.gz", "out", "ont", 8)
        self.assertEqual(cmd[:2], ["metaMDBG", "asm"])
        self.assertIn("--in-ont", cmd)
        self.assertNotIn("--in-hifi", cmd)
        self.assertEqual(cmd[cmd.index("--out-dir") + 1], "out")
        self.assertEqual(cmd[cmd.index("--threads") + 1], "8")
        self.assertEqual(cmd[cmd.index("--in-ont") + 1], "reads.fq.gz")

    def test_ont_hq_is_treated_as_ont(self):
        self.assertIn("--in-ont", metamdbg.build_command("r.fq", "o", "ont_hq", 1))

    def test_hifi_and_ccs_use_the_hifi_flag(self):
        for read_type in ("hifi", "ccs"):
            cmd = metamdbg.build_command("r.fq", "o", read_type, 1)
            self.assertIn("--in-hifi", cmd)
            self.assertNotIn("--in-ont", cmd)

    def test_every_other_read_type_uses_the_ont_flag_like_myloasm(self):
        for read_type in ("ont", "ont_hq", "rs", "sq", "nonsense", "", None):
            cmd = metamdbg.build_command("r.fq", "o", read_type, 1)
            self.assertIn("--in-ont", cmd, read_type)
            self.assertNotIn("--in-hifi", cmd, read_type)

    def test_the_hifi_decision_ignores_case_like_myloasm(self):
        self.assertIn("--in-hifi", metamdbg.build_command("r.fq", "o", "HiFi", 1))


class TestParseHeader(unittest.TestCase):
    def test_reads_coverage_and_circularity(self):
        meta = metamdbg.parse_header("ctg1 length=40 coverage=12 circular=yes")
        self.assertEqual(meta["cov"], 12.0)
        self.assertEqual(meta["circ"], "Y")

    def test_not_circular(self):
        self.assertEqual(metamdbg.parse_header("ctg2 length=8 coverage=3 circular=no")["circ"], "N")

    def test_missing_metadata_falls_back_to_defaults(self):
        meta = metamdbg.parse_header("ctg3")
        self.assertEqual(meta["cov"], 0.0)
        self.assertEqual(meta["circ"], "N")


class TestWriteAssemblyFiles(unittest.TestCase):
    def test_writes_plain_fasta_and_flye_style_info(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            src, fasta, info = (Path(tmpdir) / n for n in ("contigs.fasta.gz", "assembly.fasta", "assembly_info.txt"))
            write_metamdbg_gz(src, METAMDBG_CONTIGS)
            metamdbg.write_assembly_files(src, fasta, info)

            records = fasta.read_text().splitlines()
            self.assertEqual(records[0], ">ctg1")
            self.assertEqual(records[2], ">ctg2")

            rows = [line.split("\t") for line in info.read_text().splitlines()]
            self.assertEqual(rows[0][:4], ["#seq_name", "length", "cov.", "circ."])
            self.assertEqual(rows[1][:4], ["ctg1", "40", "12.0", "Y"])
            self.assertEqual(rows[2][:4], ["ctg2", "8", "3.0", "N"])

    def test_length_comes_from_the_sequence_not_the_header(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            src, fasta, info = (Path(tmpdir) / n for n in ("c.gz", "a.fa", "i.txt"))
            write_metamdbg_gz(src, ">ctg1 length=999 coverage=1 circular=no\nACGT\n")
            metamdbg.write_assembly_files(src, fasta, info)
            self.assertEqual(info.read_text().splitlines()[1].split("\t")[1], "4")

    def test_unrecognised_header_format_is_an_error_not_silent_zeros(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            src, fasta, info = (Path(tmpdir) / n for n in ("c.gz", "a.fa", "i.txt"))
            write_metamdbg_gz(src, ">ctg1\nACGT\n>ctg2\nACGT\n")
            with self.assertRaises(ValueError) as caught:
                metamdbg.write_assembly_files(src, fasta, info)
            self.assertIn("coverage=", str(caught.exception))

    def test_a_contig_without_metadata_among_annotated_ones_is_tolerated(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            src, fasta, info = (Path(tmpdir) / n for n in ("c.gz", "a.fa", "i.txt"))
            write_metamdbg_gz(src, ">ctg1 length=4 coverage=2 circular=no\nACGT\n>ctg2\nACGT\n")
            metamdbg.write_assembly_files(src, fasta, info)
            self.assertEqual(len(info.read_text().splitlines()), 3)

    def test_empty_contigs_give_empty_fasta_and_header_only_info(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            src, fasta, info = (Path(tmpdir) / n for n in ("c.gz", "a.fa", "i.txt"))
            write_metamdbg_gz(src, "")
            metamdbg.write_assembly_files(src, fasta, info)
            self.assertEqual(fasta.read_text(), "")
            self.assertEqual(len(info.read_text().splitlines()), 1)


class TestFindGraph(unittest.TestCase):
    def test_picks_the_highest_k(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            for name in ("assemblyGraph_k9.gfa", "assemblyGraph_k121.gfa", "assemblyGraph_k21.gfa"):
                (Path(tmpdir) / name).write_text("S\t1\tACGT\n")
            self.assertEqual(metamdbg.find_graph(tmpdir).name, "assemblyGraph_k121.gfa")

    def test_ignores_the_sequence_free_graph_and_the_other_files_metamdbg_writes_beside_it(self):
        # `metaMDBG gfa --k 121` writes these next to assemblyGraph_k121.gfa (seen on real output).
        with tempfile.TemporaryDirectory() as tmpdir:
            for name in ("assemblyGraph_k21.gfa", "assemblyGraph_k999.noseq.gfa",
                         "assemblyGraph_k999_contigPath.tsv", "assemblyGraph_k999_contigNames.csv"):
                (Path(tmpdir) / name).write_text("x")
            self.assertEqual(metamdbg.find_graph(tmpdir).name, "assemblyGraph_k21.gfa")

    def test_still_accepts_a_length_suffixed_name(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            (Path(tmpdir) / "assemblyGraph_k21_4000bps.gfa").write_text("x")
            self.assertEqual(metamdbg.find_graph(tmpdir).name, "assemblyGraph_k21_4000bps.gfa")

    def test_none_when_no_graph_was_written(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            self.assertIsNone(metamdbg.find_graph(tmpdir))


METAMDBG_LISTING = (
    "\nAvailable k value and corresponding length in bps:\n"
    "\t- 11 (2015 bps)\n\t- 21 (4015 bps)\n\t- 121 (24015 bps)\n"
)


class TestParseAvailableK(unittest.TestCase):
    def test_reads_every_listed_k(self):
        self.assertEqual(metamdbg.parse_available_k(METAMDBG_LISTING), [11, 21, 121])

    def test_nothing_listed(self):
        self.assertEqual(metamdbg.parse_available_k(""), [])
        self.assertEqual(metamdbg.parse_available_k("Available k value and corresponding length in bps:\n"), [])


class FakeMetaMdbg:
    """Stands in for subprocess.run: handles `asm`, `gfa --k 0` and `gfa --k N`."""

    def __init__(self, out, asm_returncode=0, write_contigs=True, listing=METAMDBG_LISTING, gfa_returncode=0,
                 listing_stream="stdout", listing_returncode=0):
        self.out = Path(out)
        self.asm_returncode = asm_returncode
        self.write_contigs = write_contigs
        self.listing = listing
        self.gfa_returncode = gfa_returncode
        self.listing_stream = listing_stream
        self.listing_returncode = listing_returncode
        self.commands = []

    def __call__(self, cmd, **kwargs):
        self.commands.append(list(cmd))
        self.out.mkdir(parents=True, exist_ok=True)
        if cmd[1] == "asm":
            if self.write_contigs:
                write_metamdbg_gz(self.out / "contigs.fasta.gz", METAMDBG_CONTIGS)
            (self.out / "tmp").mkdir(exist_ok=True)
            (self.out / "tmp" / "big.bin").write_text("x")
            return mock.Mock(returncode=self.asm_returncode, stdout="", stderr="")
        k = int(cmd[cmd.index("--k") + 1])
        if k == 0:
            # Which stream metaMDBG prints the k list on is not documented; a real run showed it is not stdout.
            return mock.Mock(
                returncode=self.listing_returncode,
                stdout=self.listing if self.listing_stream == "stdout" else "",
                stderr=self.listing if self.listing_stream == "stderr" else "")
        if self.gfa_returncode == 0:
            (self.out / f"assemblyGraph_k{k}.gfa").write_text(f"S\t1\tACGT\t# k={k}\n")
            (self.out / f"assemblyGraph_k{k}.noseq.gfa").write_text("S\t1\t*\n")
            (self.out / f"assemblyGraph_k{k}_contigPath.tsv").write_text("ctg1\t1\n")
        return mock.Mock(returncode=self.gfa_returncode, stdout="", stderr="gfa failed")

    def gfa_builds(self):
        return [c for c in self.commands if c[1] == "gfa" and c[c.index("--k") + 1] != "0"]


class TestRunMetamdbg(unittest.TestCase):
    def _run(self, **options):
        tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(tmpdir.cleanup)
        out = os.path.join(tmpdir.name, "metamdbg")
        fake = FakeMetaMdbg(out, **options)
        with mock.patch.object(metamdbg.subprocess, "run", side_effect=fake):
            metamdbg.run_metamdbg("reads.fq.gz", out, "ont", 4, os.path.join(tmpdir.name, "log"))
        return Path(out), fake

    def test_produces_the_three_aviary_outputs_and_removes_scratch(self):
        out, _ = self._run()
        self.assertTrue((out / "assembly.fasta").read_text().startswith(">ctg1"))
        self.assertIn("ctg1", (out / "assembly_info.txt").read_text())
        self.assertTrue((out / "assembly_graph.gfa").read_text().startswith("S\t1"))
        self.assertFalse((out / "tmp").exists())

    def test_graph_is_built_once_from_the_highest_k_before_scratch_is_removed(self):
        out, fake = self._run()
        self.assertEqual(
            fake.gfa_builds(),
            [["metaMDBG", "gfa", "--assembly-dir", str(out), "--k", "121", "--threads", "4"]])
        self.assertEqual((out / "assembly_graph.gfa").read_text(), "S\t1\tACGT\t# k=121\n")

    def test_the_k_list_is_found_on_stderr_too(self):
        out, fake = self._run(listing_stream="stderr")
        self.assertEqual(len(fake.gfa_builds()), 1)
        self.assertTrue((out / "assembly_graph.gfa").read_text().startswith("S\t1"))

    def test_the_k_list_is_used_even_if_listing_exits_non_zero(self):
        out, fake = self._run(listing_returncode=1)
        self.assertEqual(len(fake.gfa_builds()), 1)
        self.assertTrue((out / "assembly_graph.gfa").read_text().startswith("S\t1"))

    def test_when_no_k_is_listed_the_log_shows_what_metamdbg_printed(self):
        out, _ = self._run(listing="something unexpected\n")
        self.assertIn("something unexpected", (out.parent / "log").read_text())

    def test_no_listed_k_gives_an_empty_graph_and_a_log_note(self):
        out, fake = self._run(listing="")
        self.assertEqual(fake.gfa_builds(), [])
        self.assertEqual((out / "assembly_graph.gfa").read_text(), "")
        self.assertIn("assembly_graph.gfa is empty", (out.parent / "log").read_text())

    def test_a_failing_gfa_step_does_not_fail_the_assembly(self):
        out, _ = self._run(gfa_returncode=1)
        self.assertTrue((out / "assembly.fasta").exists())
        self.assertEqual((out / "assembly_graph.gfa").read_text(), "")
        log = (out.parent / "log").read_text()
        self.assertIn("metaMDBG gfa failed", log)
        self.assertIn("assembly_graph.gfa is empty", log)

    def test_nonzero_exit_is_an_error(self):
        with self.assertRaises(RuntimeError):
            self._run(asm_returncode=1)

    def test_success_without_contigs_file_is_an_error(self):
        with self.assertRaises(FileNotFoundError):
            self._run(write_contigs=False)


if __name__ == '__main__':
    unittest.main()
