"""Corrections based on the preserved first-pass phonemes and VOICEVOX moras."""
from wom21_voice import ROOT,save

def apply():
    assert (ROOT/'records/first_pass_preserved.json').exists()
    en={'1521':'fifteen twenty-one','1605':'sixteen oh five','1654':'sixteen fifty-four',
        '1774':'seventeen seventy-four','1800':'eighteen hundred','1843':'eighteen forty-three',
        '1848':'eighteen forty-eight','Alsace':'al-SASS','Sélestat':'say-lay-STAH',
        'Goethe':'GUR-tuh','Dannhauer':'DAHN-how-er'}
    ja={'エデンの園':'エデンのその','聖トマスの日':'せいトマスの日','アルバート公':'アルバートこう','と公と':'とこうと',
        '公の口ひげ':'こうの口ひげ','3世の妃':'3世のきさき'}
    save(ROOT/'records/approved_reading_corrections.json',{'en':en,'ja':ja})
    save(ROOT/'records/english_phoneme_corrections.json',{
        'al-SASS':'ælˈsæs','say-lay-STAH':'seɪleɪˈstɑː','GUR-tuh':'ˈɡɜːɹtə','DAHN-how-er':'ˈdɑːnhaʊɚ'})
if __name__=='__main__':apply()
