import time, xml.etree.ElementTree as ET, requests
NS = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
Q = ['au:Koenig_X AND ti:"young stellar objects"', 'ti:"classification scheme for young stellar objects"',
     'ti:"CSI 2264" AND ti:"dips"', 'ti:"CSI 2264" AND ti:"dippers"', 'ti:"Alcock" AND ti:"DY Per"', 'ti:"DY Persei" AND ti:"MACHO"',
     'ti:"VY Sculptoris" AND ti:"low states" AND ti:"Leach"', 'ti:"low states" AND ti:"VY Scl"', 'ti:"Gaia" AND ti:"cataclysmic" AND ti:"low state"',
     'ti:"Gaia Data Release 4" AND ti:"photometric content"', 'ti:"Gaia Data Release 4" AND ti:"BP/RP"', 'ti:"Gaia Data Release 4" AND ti:"Halpha"']
out = open("scratch/kb07_arxiv3_out.txt", "w", encoding="utf-8")
for q in Q:
    for attempt in range(3):
        try:
            r = requests.get("https://export.arxiv.org/api/query", params={"search_query": q, "max_results": 5}, timeout=60)
            root = ET.fromstring(r.text)
            out.write(f"### {q}\n")
            for e in root.findall("a:entry", NS):
                aid = e.find("a:id", NS).text.split("/abs/")[-1]
                ti = " ".join(e.find("a:title", NS).text.split())
                au = [a.find("a:name", NS).text for a in e.findall("a:author", NS)][:3]
                jr = e.find("x:journal_ref", NS)
                out.write(f"  {aid} | {e.find('a:published', NS).text[:10]} | {'; '.join(au)} | {ti} | {jr.text if jr is not None else ''}\n")
            break
        except Exception as ex:
            time.sleep(10)
            if attempt == 2: out.write(f"### {q} ERROR {ex}\n")
    out.flush(); time.sleep(4)
out.close()
