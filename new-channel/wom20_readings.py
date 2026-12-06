"""Correct clear first-pass English vowel/stress errors before timing the final tracks."""
from wom20_voice import ROOT,save,read
def apply():
    assert (ROOT/'records/first_pass_preserved.json').exists()
    en={'Origen':'OR-ih-jen','Sheba':'SHEE-bah','Ravenna':'rah-VEN-nah','Balthassar':'BAL-thuh-zar','Melchior':'MEL-kee-or'}
    phones=dict(zip(en.values(),['ˈɔːɹɪdʒən','ʃˈiːbə','ɹɑvˈɛnə','bˈælθəzɑːɹ','mˈɛlkiɔːɹ']))
    save(ROOT/'records/approved_reading_corrections.json',{'ja':{},'en':en})
    save(ROOT/'records/english_phoneme_corrections.json',phones)
if __name__=='__main__':apply()
