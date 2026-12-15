from regintel.scoring import classify, crypto_relevance, has_word, score


def test_whole_words_only():
    assert has_word("new tokens issued", "token")          # plural is fine
    assert not has_word("tokenomics explained", "token")   # part of a longer word is not


def test_classify_action_types():
    assert classify("SEC Adopts Amendments to Custody Rule") == "Final rule / adopted"
    assert classify("SEC Proposes Rules for Transfer Agents") == "Proposed rule"
    assert classify("SEC Charges Founder with Defrauding Investors") == "Enforcement"
    assert classify("SEC Announces Agenda") == "Other update"


def test_score_explains_itself():
    points, keywords = score("SEC proposes stablecoin custody rule")
    assert points == 5 + 4 + 3          # stablecoin + custody + proposes
    assert set(keywords) == {"stablecoin", "custody", "proposes"}


def test_crypto_relevance_levels():
    assert crypto_relevance("Crypto exchange charged") == "Direct"
    assert crypto_relevance("Broker-dealer fined") == "Indirect"
    assert crypto_relevance("Commission meeting notice") == "Background"
