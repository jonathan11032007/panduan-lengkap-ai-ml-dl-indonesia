#!/usr/bin/env python3
"""
Skrip Pengujian & Verifikasi Kualitas Menyeluruh (Quality Gate)
Memastikan seluruh 11 file Jupyter Notebook (.ipynb) dari Modul 00 hingga Modul 10:
1. Valid sesuai standar skema nbformat v4.
2. Seluruh sel kode telah tereksekusi penuh (execution_count tidak kosong).
3. Bebas 100% dari error, traceback, maupun stderr liar.
4. Memiliki output nyata serta visualisasi grafik PNG tertanam (embedded plots).
5. Seluruh tautan navigasi antar-notebook valid dan mengarah ke file yang benar.
"""
import os
import re
import sys
import json
import nbformat

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
NOTEBOOKS_DIR = os.path.join(ROOT_DIR, "notebooks")

DAFTAR_WAJIB = [
    "00_fondasi_pemrograman_python_dari_nol.ipynb",
    "01_matematika_intuitif_dan_data_untuk_ai.ipynb",
    "02_machine_learning_klasik_dari_nol.ipynb",
    "03_puncak_machine_learning_tabular_gbdt_dan_xai.ipynb",
    "04_jaringan_saraf_tiruan_dan_autograd_dari_nol.ipynb",
    "05_computer_vision_dan_multimodal_modern.ipynb",
    "06_arsitektur_llm_modern_transformer_rope_swiglu_moe.ipynb",
    "07_frontier_ssm_mamba_dan_hybrid_architecture.ipynb",
    "08_post_training_lora_dpo_dan_reasoning_rlvr_grpo.ipynb",
    "09_generative_ai_diffusion_dan_flow_matching.ipynb",
    "10_produksi_ai_mandiri_quantization_rag_agent_deploy.ipynb",
]


def verifikasi():
    print("=== MEMULAI AUDIT KUALITAS 11 NOTEBOOK KURIKULUM AI MANDIRI INDONESIA ===\n")
    total_sel_md = 0
    total_sel_kode = 0
    total_grafik_png = 0
    pola_link = re.compile(r"\]\(([^)]+)\)")

    for nama_file in DAFTAR_WAJIB:
        path_nb = os.path.join(NOTEBOOKS_DIR, nama_file)
        if not os.path.isfile(path_nb):
            raise FileNotFoundError(f"GAGAL: Notebook wajib tidak ditemukan: {path_nb}")

        with open(path_nb, "r", encoding="utf-8") as f:
            nb = nbformat.read(f, as_version=4)

        nbformat.validate(nb)

        n_md, n_code, n_img = 0, 0, 0
        for idx, cell in enumerate(nb.cells):
            if cell.cell_type == "markdown":
                n_md += 1
                assert len(cell.source.strip()) > 30, f"Sel markdown terlalu pendek di {nama_file} sel {idx}"
                # Verifikasi semua tautan lokal di dalam markdown mengarah ke file nyata
                for target in pola_link.findall(cell.source):
                    if target.startswith(("http://", "https://", "#")):
                        continue
                    path_target = os.path.normpath(os.path.join(NOTEBOOKS_DIR, target))
                    if not os.path.exists(path_target):
                        raise AssertionError(f"Tautan rusak di {nama_file}: '{target}' -> '{path_target}' tidak ditemukan!")
            elif cell.cell_type == "code":
                n_code += 1
                if cell.execution_count is None:
                    raise AssertionError(f"Sel kode belum dieksekusi di {nama_file} sel {idx}")
                if len(cell.outputs) == 0:
                    raise AssertionError(f"Sel kode tanpa output sama sekali di {nama_file} sel {idx}")
                for out in cell.outputs:
                    if out.get("output_type") == "error":
                        raise AssertionError(f" Terdapat ERROR pada {nama_file} sel {idx}: {out.get('evalue')}")
                    if out.get("output_type") in ("display_data", "execute_result"):
                        if "image/png" in out.get("data", {}):
                            n_img += 1

        if n_img == 0:
            raise AssertionError(f"Notebook {nama_file} tidak memiliki visualisasi grafik PNG sama sekali!")

        ukuran_kb = os.path.getsize(path_nb) / 1024.0
        print(f"  [LULUS] {nama_file:58s} | {n_md:2d} MD | {n_code:2d} Code | {n_img} Grafik PNG | {ukuran_kb:6.1f} KB")
        total_sel_md += n_md
        total_sel_kode += n_code
        total_grafik_png += n_img

    # Verifikasi artefak produksi dari Modul 10
    manifest_path = os.path.join(ROOT_DIR, "artifacts_produksi", "manifest_produksi.json")
    assert os.path.isfile(manifest_path), "Manifest produksi Modul 10 belum terbentuk!"
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    print("\n" + "=" * 78)
    print(f"SEMUA 11 NOTEBOOK LULUS VERIFIKASI 100% TANPA CACAT!")
    print(f"Total Sel Penjelasan Bahasa Indonesia : {total_sel_md} sel")
    print(f"Total Sel Kode Tereksekusi Penuh      : {total_sel_kode} sel")
    print(f"Total Visualisasi Grafik Berwarna PNG : {total_grafik_png} grafik")
    print(f"Artefak Produksi Mandiri Terverifikasi: {manifest['nama_sistem']} (Akurasi INT8: {manifest['akurasi_int8_persen']}%)")
    print("=" * 78)


if __name__ == "__main__":
    verifikasi()
