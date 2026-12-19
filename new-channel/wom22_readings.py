"""Corrections limited to the synthesized input after diagnosis of the first pass."""
from wom22_voice import ROOT, save

EN = {
    'Shuihudi': 'shway-hoo-dee',
    'Fangmatan': 'fahng-mah-tahn',
    'Wang Chong': 'wahng choong',
    'Northern Qi': 'Northern Chee',
    'Han dynasty': 'hahn dynasty',
    'Tang dynasty': 'tahng dynasty',
    'mèo': 'meh-ow',
    '217 BC': 'two seventeen B C',
    '564': 'five sixty-four',
    '1651': 'sixteen fifty-one',
}
JA = {
    '玉皇大帝': 'ぎょくこうたいてい',
    '子、丑、寅、卯': 'ね、うし、とら、う',
    '甲骨': 'こうこつ',
    '放馬灘': 'ほうばたん',
    '王充': 'おうじゅう',
    '宇文護': 'うぶんご',
}
PHONES = {
    'shway-hoo-dee': 'ʃwˈeɪ huː di',
    'fahng-mah-tahn': 'fɑŋ mɑ tˈɑn',
    'wahng choong': 'wɑŋ tʃˈuŋ',
    'meh-ow': 'mˈɛaʊ',
}
if __name__ == '__main__':
    assert (ROOT / 'records/first_pass_preserved.json').is_file()
    save(ROOT / 'records/approved_reading_corrections.json', {'en': EN, 'ja': JA})
    save(ROOT / 'records/english_phoneme_corrections.json', PHONES)
