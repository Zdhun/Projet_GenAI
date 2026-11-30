"""Construction du corpus à partir des fiches service-public.fr (flux « vosdroits »).

Source : flux de co-marquage de la DILA (lecomarquage.service-public.fr), réutilisable
sous Licence Ouverte Etalab. On ne garde que les fiches liées à l'épargne, aux placements
et à leur fiscalité, et on les convertit en sections de texte brut.
"""

from __future__ import annotations

import json
import re
import urllib.request
import zipfile
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .config import CORPUS_FILE, RAW_DIR

SOURCE_URL = "https://lecomarquage.service-public.fr/vdd/3.4/part/zip/vosdroits-latest.zip"
LICENCE = "Licence Ouverte / Open Licence (Etalab) – DILA, service-public.fr"

# Dossiers service-public.fr retenus (thème « Argent - Impôts - Consommation »)
DOSSIERS = {
    "N20376": "Livrets, plans et comptes d'épargne",
    "N517": "Épargne salariale, participation et intéressement",
    "N89": "Assurance vie",
    "N17580": "Prélèvements sociaux (CSG, CRDS)",
    "N219": "Impôt sur le revenu : calcul et paiement",
    "N247": "Impôt sur le revenu : déclaration et revenus à déclarer",
    "N19785": "Impôt sur le revenu : déductions, réductions et crédits d'impôt",
    "N20074": "Impôt sur la fortune immobilière (IFI)",
    "N31160": "Droits de succession et de donation",
    "N98": "Comptes bancaires",
}

# Balises sans contenu utile pour répondre (adresses, médias, conditions d'affichage…)
SKIP_TAGS = {
    "Condition", "Image", "Video", "Credits", "OuSAdresser", "RessourceWeb",
    "ServiceEnLigne", "TexteDeRemplacement", "Legende", "Titre", "PivotLocal",
}
SECTION_TAGS = {"Chapitre": "", "SousChapitre": "", "Cas": "Cas : ", "Situation": "Situation : "}
NOTE_TAGS = {
    "ANoter": "À noter", "ASavoir": "À savoir", "Attention": "Attention",
    "Rappel": "Rappel", "Exemple": "Exemple", "Complement": "Complément",
}

MIN_WORDS = 40

_WS = re.compile(r"\s+")


def _norm(text: str) -> str:
    return _WS.sub(" ", text).strip()


def _text(elem: ET.Element | None) -> str:
    if elem is None:
        return ""
    return _norm("".join(elem.itertext()))


@dataclass
class Section:
    path: list[str]
    lines: list[str] = field(default_factory=list)

    @property
    def text(self) -> str:
        return "\n".join(line for line in self.lines if line)


@dataclass
class Fiche:
    id: str
    title: str
    description: str
    url: str
    modified: str
    dossier_id: str
    dossier: str
    sections: list[dict]

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False)


def _render(elem: ET.Element, path: list[str], current: Section, sections: list[Section]) -> None:
    """Parcourt un bloc XML et ajoute son texte à `current` (ou à de nouvelles sections)."""
    tag = elem.tag
    if tag in SKIP_TAGS:
        return
    if tag == "Paragraphe":
        current.lines.append(_text(elem))
    elif tag == "Liste":
        for item in elem.findall("Item"):
            current.lines.append("- " + _text(item))
    elif tag == "Tableau":
        title = _text(elem.find("Titre"))
        if title:
            current.lines.append(f"Tableau : {title}")
        for row in elem.iter("Rangée"):
            cells = [_text(c) for c in row.findall("Cellule")]
            current.lines.append(" | ".join(cells))
    elif tag in NOTE_TAGS:
        label = _text(elem.find("Titre")) or NOTE_TAGS[tag]
        tmp = Section(path)
        for child in elem:
            _render(child, path, tmp, sections)
        body = " ".join(tmp.lines)
        if body:
            current.lines.append(f"{label} : {body}")
    elif tag in SECTION_TAGS:
        title = _text(elem.find("Titre"))
        new_path = path + [SECTION_TAGS[tag] + title] if title else path
        section = Section(new_path)
        sections.append(section)
        for child in elem:
            _render(child, new_path, section, sections)
    elif len(elem):
        # Conteneurs (Texte, Introduction, BlocCas, ListeSituations…) : on descend
        for child in elem:
            _render(child, path, current, sections)
    else:
        text = _text(elem)
        if text:
            current.lines.append(text)


def parse_fiche(xml_path: Path) -> Fiche:
    root = ET.parse(xml_path).getroot()
    dc = "{http://purl.org/dc/elements/1.1/}"
    title = _text(root.find(f"{dc}title"))
    description = _text(root.find(f"{dc}description"))
    modified = _text(root.find(f"{dc}date")).replace("modified", "").strip()
    dossier = root.find("DossierPere")

    intro = Section(["Introduction"])
    if description:
        intro.lines.append(description)
    sections: list[Section] = [intro]
    for tag in ("Introduction", "Texte", "ListeSituations"):
        block = root.find(tag)
        if block is not None:
            _render(block, [], intro if tag == "Introduction" else Section([]), sections)

    # Le texte placé directement sous <Texte> (hors chapitre) est rattaché à l'introduction
    kept = [
        {"path": s.path or ["Introduction"], "text": s.text}
        for s in sections
        if s.text.strip()
    ]
    return Fiche(
        id=root.get("ID", xml_path.stem),
        title=title,
        description=description,
        url=root.get("spUrl", ""),
        modified=modified,
        dossier_id=dossier.get("ID") if dossier is not None else "",
        dossier=_text(dossier.find("Titre")) if dossier is not None else "",
        sections=kept,
    )


def is_selected(xml_path: Path) -> bool:
    head = xml_path.read_text(encoding="utf-8", errors="ignore")[:12000]
    match = re.search(r'<DossierPere ID="(N\d+)"', head)
    return bool(match and match.group(1) in DOSSIERS)


def download(raw_dir: Path = RAW_DIR) -> Path:
    """Télécharge et décompresse le flux vosdroits si absent. Renvoie le dossier des XML."""
    target = raw_dir / "vosdroits"
    if target.exists() and any(target.glob("F*.xml")):
        return target
    raw_dir.mkdir(parents=True, exist_ok=True)
    archive = raw_dir / "vosdroits-latest.zip"
    if not archive.exists():
        urllib.request.urlretrieve(SOURCE_URL, archive)
    with zipfile.ZipFile(archive) as zf:
        zf.extractall(target)
    return target


def build_corpus(xml_dir: Path | None = None, out_file: Path = CORPUS_FILE) -> list[Fiche]:
    xml_dir = xml_dir or download()
    fiches = [
        parse_fiche(p)
        for p in sorted(xml_dir.glob("F*.xml"))
        if is_selected(p)
    ]
    # On écarte les pages de navigation (« recherche guidée », renvois) quasi vides
    fiches = [
        f for f in fiches
        if sum(len(s["text"].split()) for s in f.sections) >= MIN_WORDS
    ]
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with out_file.open("w", encoding="utf-8") as fh:
        for fiche in fiches:
            fh.write(fiche.to_json() + "\n")
    return fiches


def load_corpus(path: Path = CORPUS_FILE) -> list[dict]:
    with path.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]
