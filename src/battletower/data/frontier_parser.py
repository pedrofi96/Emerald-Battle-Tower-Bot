"""Extrai os sets da Battle Frontier do pokeemerald para JSON com IDs do Showdown."""
import argparse
import json
import re
from pathlib import Path

RAIZ_PROJETO = Path(__file__).resolve().parents[3]
SAIDA_PADRAO = RAIZ_PROJETO / "resources" / "frontier_mons.json"
ENTRADA_PADRAO = (
    RAIZ_PROJETO.parent / "pokeemerald" / "src" / "data" / "battle_frontier" / "battle_frontier_mons.h"
)

PADRAO_ENTRADA = re.compile(r"\[(FRONTIER_MON_\w+)\]\s*=\s*\{(.*?)\n\s*\}", re.DOTALL)
PADRAO_ESPECIE = re.compile(r"\.species\s*=\s*SPECIES_(\w+)")
PADRAO_GOLPES = re.compile(r"\.moves\s*=\s*\{([^}]*)\}")
PADRAO_ITEM = re.compile(r"\.itemTableId\s*=\s*BATTLE_FRONTIER_ITEM_(\w+)")
PADRAO_EVS = re.compile(r"\.evSpread\s*=\s*([^,\n]+)")
PADRAO_NATURE = re.compile(r"\.nature\s*=\s*NATURE_(\w+)")

FLAG_PARA_STAT = {
    "HP": "hp",
    "ATTACK": "atk",
    "DEFENSE": "def",
    "SPEED": "spe",
    "SP_ATTACK": "spa",
    "SP_DEFENSE": "spd",
}


def para_id_showdown(nome_constante: str) -> str:
    """SPECIES_MR_MIME -> 'mrmime' (já sem o prefixo)."""
    return re.sub(r"[^a-z0-9]", "", nome_constante.lower())


def extrair_campo(padrao: re.Pattern, texto: str, chave: str) -> str:
    resultado = padrao.search(texto)
    if resultado is None:
        raise ValueError(f"Campo '{chave}' não encontrado no set:\n{texto}")
    return resultado.group(1)


def interpretar_set(chave: str, corpo: str) -> dict:
    golpes_brutos = extrair_campo(PADRAO_GOLPES, corpo, "moves").split(",")
    golpes = [
        para_id_showdown(golpe.strip().removeprefix("MOVE_"))
        for golpe in golpes_brutos
        if golpe.strip() and golpe.strip() != "MOVE_NONE"
    ]

    item = extrair_campo(PADRAO_ITEM, corpo, "itemTableId")
    flags_ev = re.findall(r"F_EV_SPREAD_(\w+)", extrair_campo(PADRAO_EVS, corpo, "evSpread"))

    return {
        "id": chave.removeprefix("FRONTIER_MON_").lower(),
        "species": para_id_showdown(extrair_campo(PADRAO_ESPECIE, corpo, "species")),
        "moves": golpes,
        "item": None if item == "NONE" else para_id_showdown(item),
        "nature": para_id_showdown(extrair_campo(PADRAO_NATURE, corpo, "nature")),
        "ev_stats": [FLAG_PARA_STAT[flag] for flag in flags_ev],
    }


def extrair_sets(caminho_header: Path) -> list[dict]:
    texto = caminho_header.read_text(encoding="utf-8")
    return [interpretar_set(chave, corpo) for chave, corpo in PADRAO_ENTRADA.findall(texto)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entrada", type=Path, default=ENTRADA_PADRAO)
    parser.add_argument("--saida", type=Path, default=SAIDA_PADRAO)
    args = parser.parse_args()

    sets = extrair_sets(args.entrada)
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    args.saida.write_text(json.dumps(sets, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"{len(sets)} sets extraídos para {args.saida}")
    print("Primeiro set:", json.dumps(sets[0], ensure_ascii=False))


if __name__ == "__main__":
    main()