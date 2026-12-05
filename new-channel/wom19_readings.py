"""Explicit reading-only corrections after inspecting the preserved first pass."""
from wom19_voice import ROOT,read,save
def apply():
    assert (ROOT/'records/first_pass_preserved.json').exists()
    en={'Baizhang':'BYE-jahng','Kyoto':'KYOH-toh','Kamakura':'kah-MAH-koo-rah','Edo':'EH-doh','Sensō-ji':'SEN-soh-jee','Asakusa':'ah-SAH-koo-sah','shiku hakku':'SHEE-koo HAHK-koo'}
    phones=dict(zip(en.values(),['bˈaɪdʒɑːŋ','kjˈoʊtoʊ','kɑmˈɑkuɹɑ','ˈɛdoʊ','sˈɛnsoʊdʒiː','ɑsˈɑkusɑ','ʃˈiːkuː hˈɑkkuː']))
    ja={'108回':'ヒャクハチカイ','百八回':'ヒャクハチカイ','勅修百丈清規':'ちょくしゅうひゃくじょうしんぎ','郎瑛':'ろうえい','二十四節気':'にじゅうしせっき','七十二候':'しちじゅうにこう','数の「九」':'数の「く」','市が立ち':'いちが立ち','年越しの祓':'年越しのはらえ'}
    save(ROOT/'records/approved_reading_corrections.json',{'ja':ja,'en':en})
    save(ROOT/'records/english_phoneme_corrections.json',phones)
if __name__=='__main__':apply()
