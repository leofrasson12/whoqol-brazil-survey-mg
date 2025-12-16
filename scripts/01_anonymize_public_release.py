"""
01_anonymize_public_release.py

Objetivo
--------
Gerar arquivos prontos para repositório público (GitHub) a partir de bases privadas,
removendo identificadores diretos e reduzindo risco de reidentificação via:
- pseudonimização (PID com hash + salt local);
- remoção de timestamps/datas de nascimento/campos de texto livre;
- agrupamento de categorias raras (ocupação, renda, escolaridade, cor, estado civil);
- microagregação (k=5) em variáveis contínuas sensíveis (idade, CES, horas).

Uso (exemplo)
-------------
python scripts/01_anonymize_public_release.py \
  --in_private data_private \
  --out_public data_public

IMPORTANTE
----------
- NÃO versione (commit) data_private/ nem arquivos *_PRIVATE_*
- Armazene o salt (.anon_salt) localmente e inclua no .gitignore
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import secrets
from pathlib import Path

import numpy as np
import pandas as pd


# ----------------------------
# 1) Utilitários de anonimização
# ----------------------------

def get_or_create_salt(path: Path) -> str:
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    s = secrets.token_hex(16)
    path.write_text(s, encoding="utf-8")
    return s

def hash_id(val: str, salt: str, length: int = 12) -> str:
    h = hashlib.sha256((str(val) + "|" + salt).encode("utf-8")).hexdigest()
    return h[:length]

def microaggregate_series(s: pd.Series, k: int = 5) -> pd.Series:
    """Microagregação (k-anon parcial) para série numérica: blocos ordenados de tamanho k."""
    s_num = pd.to_numeric(s, errors="coerce")
    idx = s_num.sort_values().index
    out = s_num.copy()
    n = len(idx)
    for start in range(0, n, k):
        block_idx = idx[start:start+k]
        out.loc[block_idx] = s_num.loc[block_idx].mean()
    return out

def microaggregate_by(df: pd.DataFrame, col: str, by_cols: list[str], k: int = 5) -> pd.Series:
    out = pd.to_numeric(df[col], errors="coerce").copy()
    for _, sub in df.groupby(by_cols, dropna=False):
        out.loc[sub.index] = microaggregate_series(sub[col], k=k).loc[sub.index]
    return out

def zscore(series: pd.Series) -> pd.Series:
    s = pd.to_numeric(series, errors="coerce")
    return (s - s.mean()) / s.std(ddof=0)

# ----------------------------
# 2) Agrupamentos (reduz raridade)
# ----------------------------

def group_ocupacao(x):
    if pd.isna(x): 
        return "Não informado"
    x = str(x).strip().lower()
    if "estud" in x:
        return "Estudante"
    if "aposent" in x or "pensão" in x or "pensao" in x:
        return "Aposentado/Pensionista"
    if "do lar" in x or x == "lar":
        return "Do lar"
    if "produtor" in x or "campo" in x or "agric" in x or "rural" in x:
        return "Trabalhador rural"
    if "clt" in x or "carteira" in x or "assinada" in x:
        return "Emprego formal (CLT)"
    return "Outros"

def group_cor(x):
    if pd.isna(x):
        return "Não informado"
    x = str(x).strip().lower()
    if "branc" in x:
        return "Branco"
    if "pardo" in x or "preto" in x or "neg" in x:
        return "Pardo/Preto"
    if "amarel" in x or "indig" in x:
        return "Amarelo/Outros"
    return "Amarelo/Outros"

def group_escolaridade(x):
    if pd.isna(x):
        return "Não informado"
    x = str(x).strip().lower()
    if "analfab" in x or ("fundamental" in x and "incompleto" in x):
        return "Fundamental ou menos"
    if "fundamental completo" in x:
        return "Fundamental completo"
    if "médio" in x or "medio" in x:
        if "completo" in x:
            return "Médio completo"
        return "Médio incompleto/em andamento"
    if "superior" in x:
        return "Superior (qualquer)"
    return "Outros/Não informado"

def group_renda(x):
    if pd.isna(x):
        return "Não informado"
    x = str(x).strip().lower()
    if "não possui renda" in x or "nao possui renda" in x or "dependente" in x:
        return "Sem renda própria"
    m = re.search(r"(\d+)\s*sal", x)
    if m:
        n = int(m.group(1))
        if n <= 1:
            return "1 SM"
        if n in (2,3):
            return "2–3 SM"
        return "≥4 SM"
    return "Outros/Não informado"

def group_estado_civil(x):
    if pd.isna(x):
        return "Não informado"
    x = str(x).strip().lower()
    if "solteir" in x:
        return "Solteiro"
    if "casad" in x or "união" in x or "uniao" in x:
        return "Casado/União"
    return "Separado/Divorciado/Viúvo"


# ----------------------------
# 3) Pipeline por arquivo
# ----------------------------

def anonymize_dataset_v8(df: pd.DataFrame, salt: str) -> pd.DataFrame:
    # PID
    df = df.copy()
    if "id" in df.columns:
        df["pid"] = df["id"].apply(lambda v: hash_id(v, salt))
        df = df.drop(columns=["id"])

    # Agrupamentos
    for col, fn in [("ocupacao", group_ocupacao), ("cor", group_cor),
                    ("escolaridade", group_escolaridade), ("renda", group_renda),
                    ("estado_civil", group_estado_civil)]:
        if col in df.columns:
            df[col] = df[col].apply(fn)

    # Microagregação (k=5) em numéricos sensíveis
    if "sexo" in df.columns and "idade" in df.columns:
        df["idade"] = microaggregate_by(df, "idade", ["sexo"], k=5).round(1)
        df["idade_z"] = zscore(df["idade"])
    if "sexo" in df.columns and "CES" in df.columns:
        df["CES"] = microaggregate_by(df, "CES", ["sexo"], k=5).round(2)
        df["CES_z"] = zscore(df["CES"])
    if "sexo" in df.columns and "carga_trabalho_horas_num" in df.columns:
        df["carga_trabalho_horas_num"] = microaggregate_by(df, "carga_trabalho_horas_num", ["sexo"], k=5).round(1)
    if "sexo" in df.columns and "horas_imp0" in df.columns:
        df["horas_imp0"] = microaggregate_by(df, "horas_imp0", ["sexo"], k=5).round(1)
        df["horas_imp0_z"] = zscore(df["horas_imp0"])

    # Remover qualquer coluna de texto livre (heurística) se existir
    free_text_cols = []
    for c in df.columns:
        if df[c].dtype == "object":
            nun = df[c].nunique(dropna=True)
            if nun > 0.7 * len(df) and df[c].astype(str).str.len().median() > 25:
                free_text_cols.append(c)
    if free_text_cols:
        df = df.drop(columns=free_text_cols)

    return df

def anonymize_sociodemographic_excel(df: pd.DataFrame, salt: str) -> pd.DataFrame:
    df = df.copy()
    if "id" in df.columns:
        df["pid"] = df["id"].apply(lambda v: hash_id(v, salt))
        df = df.drop(columns=["id"])
    # Remover timestamp e campos sensíveis
    drop = [c for c in df.columns if c.lower() in {"timestamp","ajuda_preenchimento","tempo_preenchimento","comentario"}]
    drop += [c for c in df.columns if str(c).lower().endswith("_raw")]
    df = df.drop(columns=[c for c in drop if c in df.columns])

    for col, fn in [("ocupacao", group_ocupacao), ("cor", group_cor),
                    ("escolaridade", group_escolaridade), ("renda", group_renda),
                    ("estado_civil", group_estado_civil)]:
        if col in df.columns:
            df[col] = df[col].apply(fn)

    if "sexo" in df.columns and "idade" in df.columns:
        df["idade"] = microaggregate_by(df, "idade", ["sexo"], k=5).round(1)
    if "sexo" in df.columns and "CES" in df.columns:
        df["CES"] = microaggregate_by(df, "CES", ["sexo"], k=5).round(2)
    if "sexo" in df.columns and "carga_trabalho_horas_num" in df.columns:
        df["carga_trabalho_horas_num"] = microaggregate_by(df, "carga_trabalho_horas_num", ["sexo"], k=5).round(1)

    return df

def anonymize_whoqol_raw(df: pd.DataFrame, salt: str) -> pd.DataFrame:
    df = df.copy()
    # PID por linha (não há id numérico)
    df["pid"] = [hash_id(f"whoqol_{i+1}", salt) for i in range(len(df))]

    ts = pd.to_datetime(df.get("Timestamp"), errors="coerce")
    df["coleta_ano_mes"] = ts.dt.to_period("M").astype(str)

    dob = pd.to_datetime(df.get("Data de Nascimento "), errors="coerce")
    idade = (ts - dob).dt.days / 365.25
    df["idade"] = microaggregate_series(idade, k=5).round(1)

    # Remover identificadores
    for c in ["Timestamp","Identificação ","Data de Nascimento ","Comunidade"]:
        if c in df.columns:
            df = df.drop(columns=[c])

    # Recode de questão teste, se existir
    teste_col = "Você recebe dos outros o apoio de que necessita? TESTE"
    if teste_col in df.columns:
        s = df[teste_col].astype(str)
        df["apoio_teste"] = pd.to_numeric(s.str.extract(r"(\d+)")[0], errors="coerce")
        df = df.drop(columns=[teste_col])

    # Garantir itens numéricos
    for c in list(df.columns):
        if re.match(r"^\d+\s", str(c)):
            df[c] = pd.to_numeric(df[c], errors="coerce")

    return df


# ----------------------------
# 4) CLI
# ----------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in_private", type=str, default="data_private", help="Pasta com dados privados (não versionar).")
    ap.add_argument("--out_public", type=str, default="data_public", help="Pasta de saída (versionável).")
    args = ap.parse_args()

    in_dir = Path(args.in_private)
    out_dir = Path(args.out_public)
    out_dir.mkdir(parents=True, exist_ok=True)

    salt_path = Path(".anon_salt")
    salt = os.environ.get("ANON_SALT") or get_or_create_salt(salt_path)

    # Arquivos esperados (ajuste conforme seu repositório)
    f_v8   = in_dir / "dataset_analise_whoqol_v8.csv"
    f_eng  = in_dir / "dados_sociodemograficos_engineered.xlsx"
    f_para = in_dir / "dados_sociodemograficos_para_analise.xlsx"
    f_raw  = in_dir / "whoqol_respostas.csv"

    if f_v8.exists():
        df = pd.read_csv(f_v8)
        df_pub = anonymize_dataset_v8(df, salt)
        # manter apenas colunas usadas no notebook público, se desejar
        df_pub.to_csv(out_dir / "dataset_analise_whoqol_v8_public.csv", index=False, encoding="utf-8")

    if f_eng.exists():
        df = pd.read_excel(f_eng)
        df_pub = anonymize_sociodemographic_excel(df, salt)
        df_pub.to_excel(out_dir / "dados_sociodemograficos_engineered_public.xlsx", index=False)

    if f_para.exists():
        df = pd.read_excel(f_para)
        df_pub = anonymize_sociodemographic_excel(df, salt)
        df_pub.to_excel(out_dir / "dados_sociodemograficos_para_analise_public.xlsx", index=False)

    if f_raw.exists():
        df = pd.read_csv(f_raw)
        df_pub = anonymize_whoqol_raw(df, salt)
        df_pub.to_csv(out_dir / "whoqol_respostas_public.csv", index=False, encoding="utf-8")

    # Mapeamento privado (opcional)
    if f_eng.exists():
        df0 = pd.read_excel(f_eng)
        if "id" in df0.columns:
            m = pd.DataFrame({"original_id": df0["id"], "pid": df0["id"].apply(lambda v: hash_id(v, salt))})
            m.to_csv(out_dir / "anon_id_map_PRIVATE_DO_NOT_COMMIT.csv", index=False, encoding="utf-8")

    print("OK — saídas em:", out_dir.resolve())

if __name__ == "__main__":
    main()
