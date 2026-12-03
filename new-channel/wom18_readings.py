"""Corrections identified in the archived first-pass phoneme and kana queries."""
from wom18_voice import ROOT, save

# Only words whose initial model reading differs from the producer's reading.
ENGLISH = {
    "Esaias Tegnér's": ("eh-SYE-us teng-NAIR'z",'ɛsˈaɪəs tɛŋnˈɛɹz'),
    "Frithiof's": ("FRIT-yof's",'fɹˈɪtjɔfs'),
    "Doepler's": ("DUP-ler'z",'dˈʊplɚz'),
    'Gjermundbu': ('YER-moond-boo','jˈɜːɹmuːndbuː'),
    "Njál's": ("NYOWL'S",'njˈaʊlz'),
    'Gunnar': ('GOON-ar','ɡˈuːnɑːɹ'),
    'Veksø': ('VEK-suh','vˈɛksə'),
    'Grevensvænge': ('GREH-vens-veng-eh','ɡɹˈɛvənsvɛŋə'),
    'Torslunda': ('TORS-loon-da','tˈɔːɹsluːndə'),
    'Oseberg': ('OO-seh-berg','ˈuːsəbɜːɹɡ'),
    'Diodorus': ('dye-uh-DOR-us','daɪədˈɔːɹəs'),
    'Esaias Tegnér': ('eh-SYE-us teng-NAIR','ɛsˈaɪəs tɛŋnˈɛɹ'),
    'Frithiof': ('FRIT-yof','fɹˈɪtjɔf'),
    'August Malmström': ('OW-gust MALM-strurm','ˈaʊɡəst mˈɑːlmstɹɜːɹm'),
    'Bayreuth': ('BYE-roit','bˈaɪɹɔɪt'),
    'Nibelung': ('NEE-buh-loong','nˈiːbəluːŋ'),
    'Carl Emil Doepler': ('karl AY-mil DUP-ler','kɑːɹl ˈeɪmɪl dˈʊplɚ'),
    'Doepler': ('DUP-ler','dˈʊplɚ'),
    'Die Walküre': ('dee val-KÜ-reh','diː vɑːlkˈʊɹə'),
    'Hunding': ('HOON-ding','hˈuːndɪŋ'),
    'Josef Niering': ('YO-zef NEE-ring','jˈoʊzɛf nˈiːɹɪŋ'),
}
JAPANESE = {'角':'つの','頭覆い':'ずおおい','聖オーラヴ':'せいオーラヴ','11世紀':'じゅういっせいき','衣装画は':'いしょうがは'}
if __name__ == '__main__':
    assert (ROOT/'records/first_pass_preserved.json').exists()
    save(ROOT/'records/approved_reading_corrections.json',{'en':{k:v[0] for k,v in ENGLISH.items()},'ja':JAPANESE})
    save(ROOT/'records/english_phoneme_corrections.json',dict(ENGLISH.values()))
