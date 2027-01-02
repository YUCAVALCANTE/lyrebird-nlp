"""Lyrebird.nlp: lê as cartas escritas para o jogo e prepara o texto. Usado por gerar_medidas.py e pelo conteúdo."""
import re, unicodedata
from functools import lru_cache
from pathlib import Path
D = Path(__file__).resolve().parent / "dados"
CARTAS = [dict(zip(("setor", "humor", "nota", "bairro", "ano", "pt", "en"), l.split("|"))) for l in (D / "cartas.txt").read_text(encoding="utf-8").splitlines() if l and l[0] != "#"]
T = [c["pt"] for c in CARTAS]; SETOR = [c["setor"] for c in CARTAS]; BAIRRO = [c["bairro"] for c in CARTAS]; ANO = [int(c["ano"]) for c in CARTAS]
IRONIA = [c["humor"] == "i" for c in CARTAS]; HUMOR = ["-" if c["humor"] == "i" else c["humor"] for c in CARTAS]
VAZIAS = (D / "stopwords-pt.txt").read_text(encoding="utf-8").split()
NEGA = ("não", "nem", "sem", "num", "nunca", "ninguém")
VAZIAS_NEG = [w for w in VAZIAS if w not in NEGA]
TOKEN = r"\b\w+\b"
def pecas(t): return re.findall(TOKEN, t.lower())
def sem_acento(t): return "".join(c for c in unicodedata.normalize("NFD", t) if not unicodedata.combining(c))
def tem_negacao(t): return any(w in NEGA for w in pecas(t))
@lru_cache(None)
def _raiz():
    from nltk.stem.snowball import SnowballStemmer
    return SnowballStemmer("portuguese")
@lru_cache(None)
def radical(w): return _raiz().stem(w)
