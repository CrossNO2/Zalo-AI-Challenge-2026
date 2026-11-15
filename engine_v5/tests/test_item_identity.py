from dm.item_identity import canonical_key, group_items, is_group_question


def test_case_and_spacing_merge():
    assert canonical_key("Cà  phê sữa (M)") == canonical_key("cà phê sữa (m)")
    assert canonical_key("Cà phê sữa (M)") == canonical_key("Cà Phê Sữa (M)")
    assert canonical_key("Bia  Heineken 330ml") == canonical_key("Bia Heineken 330ml")


def test_missing_tone_marks_do_not_merge():
    assert canonical_key("Cà phê sữa (M)") != canonical_key("Ca phe sua (M)")
    assert canonical_key("Trứng chiên thịt bằm") != canonical_key("Trung chien thit bam")


def test_size_is_not_merged():
    assert canonical_key("Cà phê sữa (M)") != canonical_key("Cà phê sữa (L)")
    assert canonical_key("Coca 330ml") != canonical_key("Coca 500ml")


def test_group_question():
    assert is_group_question("nhóm hải sản chiếm bao nhiêu %")
    assert not is_group_question("Cà phê sữa (M) bán được bao nhiêu ly")
