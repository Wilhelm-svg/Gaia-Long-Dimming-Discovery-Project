"""Resolve arXiv IDs / journal refs for KB-07 references. Writes scratch/kb07_arxiv_out.txt."""
import time, xml.etree.ElementTree as ET, requests
NS = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
Q = [
    'ti:"Tracking down R Coronae Borealis"',
    'ti:"plethora of new R Coronae Borealis"',
    'ti:"HdC and EHe stars through the prism"',
    'ti:"dawn of a new era for dustless HdC"',
    'ti:"Comprehensive Study of the Dust Declines"',
    'ti:"DY Persei" AND au:Bhowmick',
    'ti:"DY Per"',
    'ti:"Gaia Early Data Release 3: Photometric content and validation"',
    'ti:"Gaia Data Release 3: Gaia scan-angle dependent signals"',
    'ti:"Gaia Data Release 3: Epoch photometry"',
    'ti:"Gaia Science Alerts" AND au:Hodgkin',
    'ti:"Gaia Data Release 3: Photometric variability" ',
    'ti:"Gaia Data Release 3: Summary of the variability processing"',
    'ti:"Gaia17bpp"',
    'ti:"VVV-WIT-08"',
    'ti:"ASASSN-21co"',
    'ti:"Gaia21bcv"',
    'ti:"ASASSN-21qj"',
    'ti:"Gaia-GIC-1"',
    'all:"Gaia-GIC-1"',
    'ti:"epsilon Aurigae" AND ti:"interferometric"',
    'ti:"long secondary periods" AND au:Soszynski',
    'ti:"symbiotic" AND au:Merc AND ti:Gaia',
    'ti:"symbiotic" AND au:Akras',
    'ti:"New Online Database of Symbiotic Variables"',
    'ti:"VY Sculptoris" ',
    'ti:"cataclysmic variables" AND ti:"Gaia" AND au:Abril',
    'ti:"150 pc" AND ti:"cataclysmic"',
    'ti:"extinction coefficients" AND au:"Wang" AND ti:"Gaia"',
    'ti:"Optical-mid-infrared extinction law"',
    'ti:"Gaia" AND ti:"extinction" AND au:Casagrande',
    'ti:"dippers" AND au:Cody',
    'ti:"UX Ori" AND ti:"Gaia"',
    'ti:"young stellar objects" AND ti:"WISE" AND au:Koenig',
    'ti:"Gaia Data Release 3: Analysis of the Gaia BP/RP spectra using the General Stellar Parameterizer"',
    'ti:"Gaia Data Release 3: Astrophysical parameters inference system"',
    'ti:"Statistical Issues Often Overlooked"',
    'ti:"long-period variable" AND ti:"Gaia Data Release 3"',
    'ti:"Gaia Focused Product Release" AND ti:"long-period variables"',
    'ti:"eROSITA" AND ti:"first all-sky survey" AND ti:"X-ray catalogue"',
    'ti:"nova-like" AND ti:"low state" AND ti:"Gaia"',
    'ti:"VY Scl" AND ti:"low states"',
    'ti:"R Coronae Borealis" AND ti:"Gaia" AND ti:"chromatic"',
    'ti:"Gaia Data Release 3: Cataclysmic variables"',
    'ti:"Gaia Data Release 3" AND ti:"Specific processing and validation of all-sky RR Lyrae"',
]
out = open("scratch/kb07_arxiv_out.txt", "w", encoding="utf-8")
for q in Q:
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
    except Exception as ex:
        out.write(f"### {q} ERROR {ex}\n")
    out.flush()
    time.sleep(3.1)
out.close()
print("DONE")
