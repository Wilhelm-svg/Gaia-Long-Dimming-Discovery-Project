"""Second batch of arXiv reference lookups for KB-07. Writes scratch/kb07_arxiv2_out.txt."""
import time, xml.etree.ElementTree as ET, requests
NS = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
Q = [
    'ti:"UX Ori" AND au:Grinin',
    'ti:"UXOR" OR ti:"UXors"',
    'ti:"UX Orionis" AND ti:"variab"',
    'au:Koenig AND au:Leisawitz AND ti:"WISE"',
    'ti:"dippers" AND au:Cody AND ti:"CSI 2264"',
    'ti:"planetary collision afterglow"',
    'ti:"epsilon Aurigae" AND ti:"disk"',
    'ti:"eRASS1" AND ti:"main catalogue"',
    'ti:"SRG/eROSITA all-sky survey" AND au:Merloni',
    'ti:"Gaia Data Release 4" AND ti:"photometr"',
    'ti:"Gaia Data Release 4" AND ti:"variability"',
    'ti:"Gaia Data Release 4" AND ti:"H-alpha"',
    'ti:"Gaia Data Release 4" AND ti:"artefacts"',
    'ti:"Gaia Data Release 4" AND ti:"epoch photometry"',
    'ti:"low states" AND ti:"cataclysmic"',
    'ti:"VY Scl" AND ti:"low state"',
    'ti:"nova-like" AND ti:"low states"',
    'ti:"Statistical issues" AND au:Koen',
    'ti:"long secondary periods" AND ti:"Gaia"',
    'ti:"dust-enshrouded" AND ti:"AGB" AND ti:"WISE"',
    'ti:"R Coronae Borealis" AND ti:"ASAS-SN"',
    'ti:"cataclysmic variables" AND ti:"150 pc"',
    'ti:"Symbiotic binaries in the Gaia data"',
    'ti:"IPHAS" AND ti:"second data release"',
    'ti:"Gaia" AND ti:"DY Per"',
    'ti:"Gaia" AND ti:"long-period eclipsing binaries"',
    'ti:"Boyajian" OR ti:"KIC 8462852" AND ti:"dimming"',
    'ti:"ZTF" AND ti:"dippers" AND ti:"YSO"',
    'ti:"forced photometry service" AND ti:"ZTF"',
]
out = open("scratch/kb07_arxiv2_out.txt", "w", encoding="utf-8")
for q in Q:
    for attempt in range(3):
        try:
            r = requests.get("https://export.arxiv.org/api/query", params={"search_query": q, "max_results": 6}, timeout=60)
            root = ET.fromstring(r.text)
            out.write(f"### {q}\n")
            for e in root.findall("a:entry", NS):
                aid = e.find("a:id", NS).text.split("/abs/")[-1]
                ti = " ".join(e.find("a:title", NS).text.split())
                au = [a.find("a:name", NS).text for a in e.findall("a:author", NS)][:3]
                jr = e.find("x:journal_ref", NS)
                pub = e.find("a:published", NS).text[:10]
                out.write(f"  {aid} | {pub} | {'; '.join(au)} | {ti} | {jr.text if jr is not None else ''}\n")
            break
        except Exception as ex:
            time.sleep(10)
            if attempt == 2:
                out.write(f"### {q} ERROR {ex}\n")
    out.flush()
    time.sleep(4)
out.close()
print("DONE")
