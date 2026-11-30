from pathlib import Path

from assistant.corpus import is_selected, parse_fiche

FIXTURE = Path(__file__).parent / "fixtures" / "F9999.xml"


def _sections():
    fiche = parse_fiche(FIXTURE)
    return fiche, {" > ".join(s["path"]): s["text"] for s in fiche.sections}


def test_metadata():
    fiche, _ = _sections()
    assert fiche.id == "F9999"
    assert fiche.title == "Livret test"
    assert fiche.modified == "2026-01-15"
    assert fiche.dossier_id == "N20376"
    assert fiche.url.endswith("/F9999")


def test_introduction_includes_description_and_intro_text():
    _, sections = _sections()
    intro = sections["Introduction"]
    assert "Un livret fictif pour les tests." in intro
    assert "placement sans risque." in intro


def test_chapter_with_value_note_and_table():
    _, sections = _sections()
    text = sections["Quel est le plafond ?"]
    assert "Le plafond est de 10 000 €." in text
    assert "À noter : Les intérêts ne comptent pas dans le plafond." in text
    assert "Livret test | 10 000 €" in text


def test_cases_become_subsections_and_lists_are_bulleted():
    _, sections = _sections()
    physique = sections["Qui peut l'ouvrir ? > Cas : Personne physique"]
    assert physique.splitlines() == ["- Majeur", "- Mineur avec accord"]
    assert "Âge minimum" in " ".join(sections)  # sous-chapitre
    assert sections["Qui peut l'ouvrir ? > Âge minimum"] == "Aucun âge minimum."


def test_situations_are_kept():
    _, sections = _sections()
    assert sections["Situation : Version entreprise"] == "La version entreprise a un plafond différent."


def test_skipped_blocks_are_absent():
    fiche, _ = _sections()
    everything = " ".join(s["text"] for s in fiche.sections)
    assert "Adresse à ignorer" not in everything
    assert "Simulateur à ignorer" not in everything


def test_selection_by_dossier():
    assert is_selected(FIXTURE)
