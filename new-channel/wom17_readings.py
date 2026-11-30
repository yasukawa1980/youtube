"""Synthesis-only corrections selected from the preserved EP017 first-pass queries."""
from wom17_voice import ROOT, save
EN = {'Bastet':'BASS-tet','Bubastis':'byoo-BASS-tis','Sekhmet':'SEK-met','Diodorus':'dye-uh-DOR-us','Ipuy':'ee-POO-ee','miu':'MEE-oo','Beni Hasan':'BEN-ee hah-SAHN'}
PH = dict(zip(EN.values(), ['bˈæstɛt','bjuːbˈæstɪs','sˈɛkmɛt','daɪədˈɔːɹəs','iːpˈuːi','mˈiːuː','bˈɛni hɑːsˈɑːn'], strict=True))
JA = {'伝本':'でんぽん','古王国時代':'こおうこくじだい','町ブバスティス':'町、ぶばすてぃす'}
if __name__=='__main__':
    assert (ROOT/'records/first_pass_preserved.json').exists()
    save(ROOT/'records/approved_reading_corrections.json', {'en':EN,'ja':JA})
    save(ROOT/'records/english_phoneme_corrections.json',PH)
