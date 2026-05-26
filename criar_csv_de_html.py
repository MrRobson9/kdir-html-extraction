
import sys
import threading
import os
import glob
import re

from bs4 import BeautifulSoup


def write_outputs(docs: dict, output_path: str) -> None:
    """
    Salva:
      - Um TXT por documento em "<dir_do_output>/output/"
      - Um arquivo de saída "output_path" (texto) e também um CSV correspondente
    """

    out_dir = os.path.dirname(os.path.abspath(output_path)) or "."
    txt_dir = os.path.join(out_dir, "output")
    os.makedirs(txt_dir, exist_ok=True)

    print(f"[✔] Salvando novos arquivos ({txt_dir}/)")

    rows = ['Data da decisão, Número do processo, Comarca, Vara, Nome do Juiz, Nome completo do réu']

    for key in docs:
        doc = docs[key]

        # salva txt do documento
        txt_file = os.path.join(txt_dir, f'{doc["nome"]}.txt')
        with open(txt_file, "w", encoding="utf-8") as out:
            out.write("\n".join(doc["texto"]))

        # monta linha do CSV (mantendo a mesma lógica do script original)
        sheet_numero = doc["nome"].upper()

        # defensivo: evita IndexError em documentos incompletos
        def safe_get(idx: int, default: str = "N/A") -> str:
            return doc["texto"][idx] if idx < len(doc["texto"]) else default

        sheet_data = safe_get(7, "Data de Disponibilização: N/A").replace("Data de Disponibilização: ", "").upper()
        sheet_comarca = safe_get(4, "Comarca: N/A").replace("Comarca: ", "").upper()
        sheet_vara = safe_get(6, "Vara: N/A").replace("Vara: ", "").upper()
        sheet_juiz = safe_get(3, "Magistrado: N/A").replace("Magistrado: ", "").upper()

        last_line = safe_get(len(doc["texto"]) - 1, "")
        sheet_reu = re.findall(r"^Réu:[\r\n]+(.*)$", last_line, re.MULTILINE)
        sheet_reu = sheet_reu[0].upper() if len(sheet_reu) > 0 else "N/A"

        row = ",".join([sheet_numero, sheet_data, sheet_comarca, sheet_vara, sheet_juiz, sheet_reu])
        rows.append(row)

        # limpa para reduzir memória (como no original)
        doc.pop("texto", None)
        doc["arquivo"] = txt_file

    # decide nomes finais (mantendo compatibilidade: grava "base" e também ".csv")
    output_abs = os.path.abspath(output_path)

    if output_abs.lower().endswith(".csv"):
        csv_path = output_abs
        paths_to_write = [(csv_path, rows)]  # grava só o CSV
    else:
        base_path = output_abs
        csv_path = output_abs + ".csv"
        paths_to_write = [(base_path, rows), (csv_path, rows)]


    print(
        "[✔] Salvando arquivosaida com formato csv no padrão: "
        "(a) Data da decisão, (b) Número do processo, (c) Comarca, "
        "(d) Vara, (e) Nome do Juiz e (f) Nome completo do réu\n"
    )

    for p, content in paths_to_write:
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(content) + "\n")

def load_dataset(input_dir: str) -> dict:
    """Carrega o dataset a partir de <input_dir>/*/*/*.html."""
    print("[✔] Dataset")
    pattern = os.path.join(os.path.abspath(input_dir), "**", "*.html")
    print(pattern)

    documents = {}
    files = glob.glob(pattern, recursive=True)

    if not files:
        print(f"[✖] Nenhum arquivo .html encontrado em: {pattern}")
        return documents

    for i, file in enumerate(files, start=1):
        klass = os.path.normpath(file).split(os.sep)[-2]

        with open(file, "r", encoding="utf-8", errors="replace") as fp:
            document = fp.read()

        html = BeautifulSoup(document, "html.parser").find(id="divDadosResultado")
        if html:
            html = html.find("table")
            for table in html.find_all("table"):
                texts = []
                trs = table.find_all("tr", class_="fonte")
                trs_l = len(trs)

                for trs_i, tr in enumerate(trs):
                    if trs_i == trs_l - 1:
                        for div in tr.find_all("div", attrs={"align": "justify"}):
                            texts.append(div.text.replace("\n\n", "\n").replace("\t", "").strip())
                    else:
                        texts.append(tr.text.replace("\n", "").replace("\t", "").strip())

                texts.insert(len(texts) - 1, "\n")
                name = texts[0] if texts else os.path.basename(file)

                if name not in documents:
                    documents[name] = {"nome": name, "classe": klass, "texto": texts}

        sys.stdout.write(
            "\r" + f"[✔] Processando: {i}/{len(files)} " + f"{(i/len(files)*100):.2f}%"
        )
        sys.stdout.flush()

    print()  # quebra de linha após a barra de progresso
    return documents


def help() -> None:
    print("Uso:")
    print("  python arquivo.py <pastaentrada> <arquivosaida>")
    print()
    print("Exemplo:")
    print("  python arquivo.py ./data/tjsp ./resultado")
    sys.exit(0)


def main() -> int:
    argv = sys.argv[1:]

    if not argv or (len(argv) == 1 and argv[0].lower() in {"help", "-h", "--help"}):
        help()

    if len(argv) != 2:
        print("[✖] Argumentos inválidos.")
        help()

    input_dir, output_path = argv[0], argv[1]

    if not os.path.isdir(input_dir):
        print(f"[✖] Diretório de entrada não localizado!\n[✖] {os.path.abspath(input_dir)}\n")
        return 1

    def run():
        docs = load_dataset(input_dir)
        if docs:
            write_outputs(docs, output_path)

    # Corrige o bug do script original: target deve ser a função, não o retorno dela.
    process = threading.Thread(name="process", target=run)
    process.start()
    process.join()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())