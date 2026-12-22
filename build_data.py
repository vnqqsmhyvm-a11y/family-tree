# NOTE (Dec 22, 2026): data.json was updated directly to add Max's mother's side (Carol Ann (Smith) Leach,
# Robert Aloicious Cornelius Smith, Florence Pearl (Schroeder) Smith). Re-running this script would overwrite
# those additions, so update data.json by hand or port the changes here first.
# Builds /workspace/family-tree-site/data.json from the verified Phase 1 research.
# Re-run after editing:  python3 build_data.py
# Privacy: anyone living (or living status unknown) keeps ONLY name + family links.
import json, re, copy

R = json.load(open('/workspace/leach-family-tree/research.json'))
KB = open('/workspace/personal-kb-tmp/archive/personal/Family Tree.md').read()
KB = KB[KB.index('* Andrew Jackson Caffey'):].strip()

MONTHS = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
def fmt(d):
    if not d: return None
    d = str(d)
    m = re.match(r'^(\d{4})-(\d{2})-(\d{2})$', d)
    if m: return f"{MONTHS[int(m.group(2))-1]} {int(m.group(3))}, {m.group(1)}"
    return d
def yr(d):
    if not d: return None
    m = re.search(r'(\d{4})', str(d))
    return m.group(1) if m else None

people = {p['id']: copy.deepcopy(p) for p in R['people']}
people['P-CAROL'] = {
  "id": "P-CAROL", "name": "Carol Ann \"Rusty\" (Smith) Leach", "nickname": "Rusty", "generation": 2,
  "relation_to_max": "mother", "line": None, "living": False, "ancestor": False,
  "birth": {"date": "1945-10-26", "place": "Summit, New Jersey"},
  "death": {"date": "2025-02-03", "place": "Bristow, Oklahoma"},
  "notes": ["Robert's wife of fifty-five years. Worked as an LPN at Hillcrest Medical Center in the burn center for many years; choir director for a few years at the Bristow First United Methodist Church."],
  "sources": ["S-CAROL"], "confidence": "verified"}

LIVING = {pid for pid, p in people.items() if p.get('living') is True or p.get('living') == 'unknown'}

SHORT = {
 'P-MAX':'Max Leach','P-ROBERT':'Robert A. Leach','P-JOHN':'John S. Leach','P-ORA':'Ora Bell Caffey',
 'P-JIM':'Jim Caffey','P-MYRTLE':'Myrtle Kepley','P-AJ':'A.J. Caffey','P-ALICE':'Alice Spell',
 'P-RPK':'Robert P. Kepley','P-EW':'Elizabeth Williams','P-WHC':'Wm. Hooper Caffey','P-MS':'Mary Shellcoat',
 'P-WSPELL':'William Spell','P-EDAVIS':'Eliza Davis','P-JC7':'John Caffey','P-MB':'Mary Buchanan',
 'P-JC8':'John Caffey','P-SOPHIA':'Suffiah (Sophia)'}

# Fan chart (ahnentafel numbering, 1 = Max). Only the paternal line is traced.
AHN = {1:'P-MAX',2:'P-ROBERT',4:'P-JOHN',5:'P-ORA',10:'P-JIM',11:'P-MYRTLE',20:'P-AJ',21:'P-ALICE',
       22:'P-RPK',23:'P-EW',40:'P-WHC',41:'P-MS',42:'P-WSPELL',43:'P-EDAVIS',80:'P-JC7',81:'P-MB'}
AHN_LEADS = {160:'P-JC8',161:'P-SOPHIA'}   # shown only when "research leads" is switched on

def branch_of(pid):
    p = people[pid]
    if pid in ('P-MAX','P-ROBERT','P-JOHN','P-FRED','P-JYMAY'): return 'leach'
    if pid in ('P-RPK','P-EW','P-MYRTLE'): return 'kepley'
    if pid in ('P-WSPELL','P-EDAVIS','P-MB'): return 'spell'
    if pid in ('P-ORA','P-JIM','P-AJ','P-ALICE','P-WHC','P-MS','P-JC7','P-JC8','P-SOPHIA','P-MC','P-SE','P-JC10'): return 'caffey'
    return 'collateral'

BIOS = {
 'P-MAX': "Max asked for this family tree, tracing his father's line back through his grandparents John S. Leach and Ora Bell Caffey. His paper records, stories and pictures can be added here after Christmas.",
 'P-ROBERT': "Max's father and the son of John S. Leach and Ora Bell Caffey. He is named \"Robert Andrew Leach\" in his wife Carol's obituary and on the RootsWeb John S. Leach family page, and he appears among the grandchildren (\"Fred and Robert Leach\") in his grandmother Myrtle Caffey's 1971 obituary.",
 'P-JENNIFER': "Max's sister, named with him in their mother Carol's obituary (\"two children, Jennifer Joan and Max Andrew\").",
 'P-JOHN': "Max's paternal grandfather. John S. Leach was born June 9, 1921 and married Ora Bell Caffey in 1939 in Roger Mills County, Oklahoma. He was a World War II veteran; his stone in Strong City Cemetery reads \"Hus of Ora Belle Vet WW II\". A RootsWeb family page notes he was \"Sheriff in Cheyenne, Ok, at one time.\" He was called \"Johnny\": Jim Caffey's 1950 obituary names \"Mrs. Johnny Leach of Strong City\". He died April 2, 1984 and is buried in Strong City Cemetery. His birthplace and parents have not been found in the records read so far.",
 'P-ORA': "Max's paternal grandmother. Ora Bell Caffey was born December 3, 1920 in Strong City, Roger Mills County, Oklahoma, the daughter of Jim and Myrtle Caffey. She married John S. Leach in 1939. She lived in Strong City (1950) and later in Hollis (1971), and died November 8, 2011 in Wellston, Lincoln County, Oklahoma. A 2012 blog by a Strong City cousin remembers her decorating family graves every Memorial Day.",
 'P-FRED': "Robert's brother and Max's uncle, son of John and Ora Bell. He served in the US Navy. His Strong City Cemetery listing reads \"Son of John & Ora Bell\".",
 'P-JYMAY': "Robert's sister and Max's aunt, daughter of John and Ora Bell. She is probably the aunt Max wants to share this archive with; that still needs confirming. She married Billie Leroy Davis.",
 'P-JIM': "Ora Bell's father. Andrew Jackson \"Jim\" Caffey Jr. was born August 3, 1868 in Keatchie, DeSoto Parish, Louisiana. Around 1873, at age five, he moved with his family to Comanche County, Texas. He worked as a cowboy on the NVN, Turkey Track, Adobe and N Bar N ranches and helped drive herds to the Texas panhandle and to Montana. On April 19, 1892 he took part in the Cheyenne-Arapaho Land Run and claimed land in Roger Mills County between his half-brothers John and Shell. In 1903-1904 he made a trip to Argentina. He married Myrtle Mae Kepley on December 8, 1904 in Cheyenne. The couple first lived in a half-dugout (sod) house and later built a two-room house. He died at home near Strong City on April 23, 1950 after an illness of 4 1/2 years, and is buried in Strong City Cemetery.",
 'P-MYRTLE': "Ora Bell's mother. Myrtle Mae Kepley was born December 4, 1882 in Bolivar, Polk County, Missouri, to Robert P. and Elizabeth Kepley. She married Jim Caffey on December 8, 1904. Her obituary calls her \"a pioneer of Roger Mills County which she and her husband helped develop\" and notes she was a charter member of the Cheyenne Rebekah Lodge for 69 years. She died January 17, 1971 at Community Hospital in Elk City, aged 88, and is buried in Strong City Cemetery.",
 'P-ETHEL': "Ora Bell's older sister, born October 24, 1909. She married John Joseph Herman Horstkoetter. She died September 29, 1975 in Strong City and is buried in Strong City Cemetery.",
 'P-INFANT': "A son of Jim and Myrtle Caffey who died in infancy. The RootsWeb family page says: \"This baby only lived one hour and thirty minutes. He was not named.\" The cemetery listing reads \"CAFFEY, Baby ... Son of Jim and Myrtle\".",
 'P-AJ': "Jim Caffey's father. Andrew Jackson Caffey was born August 21, 1826 in Lowndesboro, Alabama. He married Caroline Cornelia Graves on December 6, 1849 in Lowndes County, Alabama; after her death in 1864 he married Alice Spell on October 17, 1865 in Louisiana. He farmed in Comanche County, Texas. He died in 1905 in Brownwood, Texas (the day is disputed: May 14 in Max's note, April 14 on RootsWeb) and is buried in Caffey Cemetery, Mercer's Gap, Comanche County.",
 'P-ALICE': "Jim Caffey's mother and A.J. Caffey's second wife. Alice Spell was born April 18, 1844 in Louisiana (Max's note: Keatchie, LA). She married A.J. Caffey on October 17, 1865. In 1907 she moved into her son William Spell Caffey's home and lived there until her death on October 31, 1934 in Hermleigh, Scurry County, Texas, at age 90. She is buried in Hermleigh Cemetery.",
 'P-CAROLINE': "A.J. Caffey's first wife, born about 1829 in Alabama. She was the mother of his older children, including John Durham and James Rochelle \"Shell\" Caffey. RootsWeb records that she \"died of a rattlesnake bite on July 10, 1864. She was 35 years old.\" She is not Max's ancestor.",
 'P-JDC': "Jim Caffey's half-brother, born August 8, 1858 in Montgomery County, Alabama. The OKGenWeb land-run list names \"Caffey, Andrew Jackson, Jr., John Durham, Rochelle 'Shell'\". He died June 1, 1934 in Strong City and is buried in Strong City Cemetery.",
 'P-SHELL': "Jim Caffey's half-brother, born August 10, 1860 in Louisiana. His 1913 Cheyenne Star obituary says he \"was among the early settlers in Roger Mills County and has been a resident of this county ever since the opening\" and that \"He leaves a wife and seven children and two brothers, John and Jim Caffey\". RootsWeb places his burial at Snakey Bend Cemetery; the obituary says funeral services were held at Custer Bend Cemetery.",
 'P-WHC': "A.J. Caffey's father, per RootsWeb. William Hooper Caffey was born January 1, 1793 in Rockingham, Guilford County, North Carolina, and married Mary (Shellcoat) Shelcott in 1818 in North Carolina. A quoted history describes the couple as \"both natives of North Carolina who removed to Montgomery County, the former a wealthy planter and owner of the paper that was afterwards merged into the 'Montgomery Advertiser'\". He died December 30, 1836 in Lowndesboro, Montgomery County, Alabama.",
 'P-MS': "A.J. Caffey's mother, per RootsWeb. Mary (Shellcoat/Shelcott) Caffey was born May 3, 1796 in Rockingham, Guilford County, North Carolina, and married William Hooper Caffey in 1818.",
 'P-JC7': "William Hooper Caffey's father, per RootsWeb: a Revolutionary War soldier. John Caffey was born in 1752 (an Alabama archives extract says 1751 or 1752) in Cambridge, Dorchester County, Maryland. He enlisted as a private in Capt. Thomas Woolford's 6th Independent Maryland Company on February 23, 1776 at Cambridge. He married Mary Buchanan in 1778. The family moved to Guilford County, North Carolina (the narrative says 1795), and in 1817 to Montgomery County, Alabama. In 1825 he was among the old veterans who greeted Lafayette in Montgomery. He died on August 19; the year is given as 1826 on the family page and 1828 in the archives extract quoted on the same page.",
 'P-MB': "Wife of the Revolutionary soldier John Caffey, whom she married in 1778 in Cambridge, Maryland. She was born December 18, 1755 in Virginia and died in 1817 in Guilford County, North Carolina.",
 'P-RPK': "Myrtle's father. Robert Preston Kepley was born March 2, 1859 in Polk County, Missouri, and married Elizabeth Williams there in 1882. He moved from Missouri to Texas in 1889, then in 1894 to Allen, Oklahoma, and later homesteaded near Strong City, Roger Mills County. He was a charter member of the Odd Fellows lodge in Cheyenne. He died at his home in Elk City on October 18, 1961, aged 102, and is buried in Kiowa Cemetery, south of Hammon.",
 'P-EW': "Myrtle's mother, named \"Elizabeth Estle Williams\" on RootsWeb and \"Elizabeth Kepley\" in Myrtle's obituary. She married Robert Kepley in Polk County, Missouri, in 1882 and died January 20, 1908.",
 'P-WSPELL': "Alice Spell's father. Alice's Texas death record, quoted on RootsWeb, gives \"Father's name: William Spell, Father's birthplace: La.\"",
 'P-EDAVIS': "Named as Alice Spell's mother only on a compiled RootsWeb family page. Unconfirmed.",
 'P-JC8': "Unconfirmed lead. RootsWeb makes this John Caffey (born about 1729, Dorchester County, Maryland) the father of the Revolutionary soldier, but an Alabama Archives extract quoted on the same site says the soldier was \"son of Michael and Mary (Hooper) Caffey\".",
 'P-SOPHIA': "Unconfirmed lead. RootsWeb names Suffiah (Sophia) as the wife of John Caffey (born about 1729).",
 'P-MC': "Unconfirmed lead on the RootsWeb chain (born about 1690, Ireland). The Alabama Archives extract instead names Michael and Mary (Hooper) Caffey as the Revolutionary soldier's parents, so the generations above the soldier remain unresolved.",
 'P-SE': "Unconfirmed lead. RootsWeb names Sarah (Ennals) Caffey as Michael Caffey's wife.",
 'P-JC10': "Unconfirmed lead. RootsWeb describes him as \"Linen Merchant - Ulster Ireland\"; the Alabama Archives extract calls the Ulster linen merchant the grandfather of the Revolutionary soldier.",
 'P-CAROL': "Max's mother and Robert's wife. Carol Ann \"Rusty\" Smith and Robert Andrew Leach were married on November 21, 1969. She died February 3, 2025.",
}

# Infant note check: the quoted sentence - confirm source text

# ======================= relationships =======================
parents, children, spouses = {}, {}, {}
rels_out = []
for r in R['relationships']:
    rels_out.append(copy.deepcopy(r))
    if r.get('type') == 'spouse':
        if str(r['b']).startswith('P-'):
            spouses.setdefault(r['a'], []).append(r['b']); spouses.setdefault(r['b'], []).append(r['a'])
        continue
    if r['confidence'] == 'uncertain':
        continue  # uncertain parent links stay in Research Leads only
    parents.setdefault(r['child'], []).append(r['parent'])
    children.setdefault(r['parent'], []).append(r['child'])
for c in ['P-JENNIFER', 'P-MAX']:
    parents[c].append('P-CAROL')
    rels_out.append({"parent": "P-CAROL", "child": c, "confidence": "verified", "sources": ["S-CAROL"]})
parents['P-INFANT'] = ['P-JIM', 'P-MYRTLE']
spouses['P-ROBERT'] = ['P-CAROL']; spouses['P-CAROL'] = ['P-ROBERT']
children['P-CAROL'] = ['P-JENNIFER', 'P-MAX']
def okey(pid):
    y = yr((people[pid].get('birth') or {}).get('date'))
    return int(y) if y else 9999
children.setdefault('P-MYRTLE', []).append('P-INFANT')
children['P-CAROLINE'] = ['P-JDC', 'P-SHELL']
parents['P-JDC'] = ['P-AJ', 'P-CAROLINE']; parents['P-SHELL'] = ['P-AJ', 'P-CAROLINE']
children['P-AJ'] = sorted(set(children.get('P-AJ', []) + ['P-JDC', 'P-SHELL']), key=okey)
for k in children: children[k] = sorted(set(children[k]), key=okey)

# ======================= sources -> artifacts =======================
SRC = {s['id']: s for s in R['sources']}
def stype(t):
    t = t.lower()
    if 'obituary' in t or 'funeral' in t: return 'Obituary'
    if 'cemetery' in t or 'grave' in t or 'memorial' in t: return 'Cemetery'
    if 'marriage' in t: return 'Marriage'
    if 'compiled' in t: return 'RootsWeb/Genealogy'
    if 'family note' in t or 'family statement' in t or 'blog' in t or 'memoir' in t: return 'Personal Note'
    return 'Historical'
ART_META = {
 'S-KB': dict(year=None, date='Family note (split out July 13, 2026)', place='Caffey line', people=['P-AJ','P-ALICE','P-JIM','P-MYRTLE','P-ETHEL','P-ORA','P-INFANT'],
   excerpt="Apr 19, 1892 - Cheyenne-Arapaho Land Run ... made claim on land in between John & Shell", text=KB),
 'S-MAX': dict(year='2026', date='Dec 22, 2026', place=None, people=['P-MAX','P-ROBERT','P-JOHN','P-ORA'],
   excerpt="Max Leach -> Robert Leach -> John Leach and Max Leach -> Robert Leach -> Ora Bell Caffey",
   text="Max asked for a family tree of his father's line:\n\nMax Leach -> Robert Leach -> John Leach\n\nand\n\nMax Leach -> Robert Leach -> Ora Bell Caffey\n\nHe wants to share it with his dad and his dad's sister. He has paper records, stories and pictures that can be digitized into this archive after Christmas."),
 'S-CAROL': dict(year='2025', date='Feb 3, 2025', place='Bristow, Oklahoma', people=['P-CAROL','P-ROBERT','P-JENNIFER','P-MAX'],
   excerpt="On November 21, 1969, Carol Ann Smith and Robert Andrew Leach were united in marriage. From this union were born two children, Jennifer Joan and Max Andrew.",
   text="Carol Ann \"Rusty\" Leach was born October 26, 1945, to Robert Aloicious Cornelius and Florence Pearl Smith in Summit, New Jersey. She departed this life February 3, 2025, at the age of 79.\n\nOn November 21, 1969, Carol Ann Smith and Robert Andrew Leach were united in marriage. From this union were born two children, Jennifer Joan and Max Andrew.\n\nShe is survived by her husband of fifty-five years, Robert Leach; two children, Jennifer Joan Leach, Max Andrew Leach and wife Allison ...\n\n(Excerpt. The rest of the obituary is available at the source link.)"),
 'S-RW-JL': dict(year='2015', date='Revised Jun 6, 2015', place='Strong City, Roger Mills Co., OK', people=['P-JOHN','P-ORA','P-FRED','P-JYMAY','P-ROBERT','P-JIM','P-MYRTLE'],
   excerpt="Husband: John S. Leach. Born: 09 Jun 1921. Married: 1939 at: , Roger Mills Co, Ok. Died: 02 Apr 1984. Buried: Strong City Cemetery. About John S. Leach: Sheriff in Cheyenne, Ok, at one time",
   text="John S. Leach Family (EilandFamily, RootsWeb)\n\nHusband: John S. Leach\nBorn: 09 Jun 1921\nMarried: 1939 at: , Roger Mills Co, Ok\nDied: 02 Apr 1984\nBuried: Strong City Cemetery, Roger Mills Co, Ok\nFather: (blank)\nMother: (blank)\n\nWife: Ora Bell Caffey\nBorn: 03 Dec 1920 at: Strong City, Roger Mills Co, Ok\nFather: Andrew Jackson (Jim) Caffey Jr.\nMother: Myrtle Mae Kepley\n\nChildren:\nFred Spencer Leach\nJymay Marie Leach (spouse: Billie Leroy Davis)\nRobert Andrew Leach\n\nAbout John S. Leach:\nSheriff in Cheyenne, Ok, at one time"),
 'S-RW-JIM': dict(year='1950', date='RootsWeb family page', place='Strong City, Roger Mills Co., OK', people=['P-JIM','P-MYRTLE','P-ETHEL','P-INFANT','P-ORA','P-RPK','P-EW'],
   excerpt="Husband: Andrew Jackson (Jim) Caffey Jr. Born: 03 Aug 1868 at: Keatchie, DeSoto Parish, La. Married: 08 Dec 1904 at: Cheyenne, Roger Mills Co, Ok. Died: 23 Apr 1950 at: Strong City.",
   text=None),
 'S-RW-AJ': dict(year='1905', date='RootsWeb family page', place='Louisiana / Texas', people=['P-AJ','P-ALICE','P-JIM','P-WSPELL','P-EDAVIS'],
   excerpt="Died: 14 Apr 1905 at: Brownwood, Brown Co, Tx. Buried: Caffey Cemetery Mercer's Gap, Comanche Co, Tx. Alice moved into her son William Spell Caffey's home in 1907.",
   text=None),
 'S-RW-AJ1': dict(year='1864', date='RootsWeb family page', place='Alabama / Louisiana', people=['P-AJ','P-CAROLINE','P-JDC','P-SHELL'],
   excerpt="Mrs. Caroline Caffey died of a rattlesnake bite on July 10, 1864. She was 35 years old.", text=None),
 'S-RW-WHC': dict(year='1836', date='RootsWeb family page', place='North Carolina / Alabama', people=['P-WHC','P-MS','P-AJ','P-JC7','P-MB'],
   excerpt="both natives of North Carolina who removed to Montgomery County, the former a wealthy planter and owner of the paper that was afterwards merged into the \"Montgomery Advertiser\"", text=None),
 'S-RW-JC7': dict(year='1776', date='RootsWeb family page', place='Maryland / North Carolina / Alabama', people=['P-JC7','P-MB','P-WHC'],
   excerpt="show that John Caffey enlisted in that company as private at Cambridge, Maryland, on February 23, 1776.", text=None),
 'S-RW-JC8': dict(year='1729', date='RootsWeb family page', place='Maryland / North Carolina', people=['P-JC8','P-SOPHIA','P-JC7'],
   excerpt="Husband: John Caffey. Born: Abt 1729 at: , Dorchester Co, Md. Wife: Suffiah (Sophia) Unknown.", text=None),
 'S-RW-MC': dict(year='1690', date='RootsWeb family page', place='Ireland / Maryland', people=['P-MC','P-SE','P-JC8'],
   excerpt="Husband: Michael Caffey. Born: Abt 1690 at: , , Ireland. Died: 1754 at: , Dorchester Co, Md.", text=None),
 'S-RW-JC10': dict(year='1650', date='RootsWeb family page', place='Ulster, Ireland', people=['P-JC10','P-MC'],
   excerpt="About John Caffey: Linen Merchant - Ulster Ireland", text=None),
 'S-RW-KEP': dict(year='1961', date='RootsWeb family page', place='Missouri / Oklahoma', people=['P-RPK','P-EW','P-MYRTLE'],
   excerpt="Services for Robert Preston Kepley, 102 year old retired farmer-rancher, Elk City ... Born March 2, 1859 in Polk Co, Mo", text=None),
 'S-RW-SPELL': dict(year=None, date='RootsWeb family page', place='Louisiana', people=['P-WSPELL','P-EDAVIS','P-ALICE'],
   excerpt="Husband: William Spell. Wife: Eliza Davis. Children: Alice Spell, born 18 Apr 1844 at: , , La.", text=None),
 'S-RW-DAVIS': dict(year=None, date='RootsWeb family page', place=None, people=['P-JYMAY','P-JOHN','P-ORA'],
   excerpt="Wife: Jymay Marie Leach. Father: John S. Leach. Mother: Ora Bell Caffey.", text=None),
 'S-MYRTLE': dict(year='1971', date='Jan 1971 (Cheyenne Star)', place='Strong City, Oklahoma', people=['P-MYRTLE','P-JIM','P-ORA','P-JOHN','P-RPK','P-EW','P-FRED','P-ROBERT'],
   excerpt="\"Myrtle was a pioneer of Roger Mills County which she and her husband helped develop.\" Born December 4, 1882 in Bolivar, Polk County, Missouri, to Robert P. and Elizabeth Kepley.",
   text="Myrtle Mae Kepley Caffey obituary (Cheyenne Star, 1971), as summarized in the Phase 1 research notes:\n\n- Born December 4, 1882 in Bolivar, Polk County, Missouri, to Robert P. and Elizabeth Kepley.\n- Died January 17, 1971 at Community Hospital, Elk City, Oklahoma, age 88.\n- Buried in Strong City Cemetery.\n- Charter member of the Cheyenne Rebekah Lodge for 69 years.\n- \"Myrtle was a pioneer of Roger Mills County which she and her husband helped develop.\"\n- Funeral at the Baptist Church, Strong City, Jan 19, 1971.\n- Survivors named include \"Ora Bell Leach of Hollis\", son-in-law \"John Leach\", and grandchildren \"Fred and Robert Leach\".\n\n(The full transcription was summarized rather than saved during research.)"),
 'S-JIM-OBIT': dict(year='1950', date='Apr 1950 (Cheyenne Star)', place='Strong City, Oklahoma', people=['P-JIM','P-MYRTLE','P-ETHEL','P-ORA'],
   excerpt="Jim Caffey, a pioneer resident of Roger Mills County, passed away at his home near Strong City, Sunday, April 23, 1950 after an illness that lingered during the past 4 1/2 years.", text=None),
 'S-SC-CEM': dict(year=None, date='Cemetery transcription', place='Strong City Cemetery, Roger Mills Co., OK', people=['P-JIM','P-MYRTLE','P-INFANT','P-ETHEL','P-JDC','P-FRED','P-JOHN'],
   excerpt="CAFFEY, Myrtle Mae Kepley 04 Dec 1882 - 17 Jan 1971. LEACH, Fred Spencer 28 Jan 1940 - 18 Mar 2000. LEACH, John S. 09 Jun 1921 - 02 Apr 1984.", text=None),
 'S-SC-CEM2': dict(year=None, date='Cemetery listing', place='Strong City Cemetery, Roger Mills Co., OK', people=['P-JIM','P-MYRTLE','P-INFANT','P-ETHEL','P-JDC','P-FRED','P-JOHN'],
   excerpt="LEACH, John S. 09JUN1921 - 04-02-1984 Hus of Ora Belle Vet WW II / LEACH, Fred Spencer 28JAN1940 - 18MAR2000 Son of John & Ora Bell", text=None),
 'S-WT-ORA': dict(year='2011', date='WikiTree profile', place='Strong City / Wellston, Oklahoma', people=['P-ORA','P-JOHN'],
   excerpt="Ora Bell (Caffey) Leach (1920-2011); died Nov 8, 2011, Wellston, Lincoln County, Oklahoma.",
   text="WikiTree profile Caffey-224: Ora Bell (Caffey) Leach (1920-2011).\n\nBorn Dec 3, 1920, Strong City, Roger Mills County, Oklahoma. Died Nov 8, 2011, Wellston, Lincoln County, Oklahoma. WikiTree calls her husband \"John Spencer Leach\" (John's middle name is not confirmed by a primary record)."),
 'S-MD-ORA': dict(year='2011', date='Nov 8, 2011', place='Oklahoma', people=['P-ORA'],
   excerpt="Official Obituary of Ora Bell Leach, December 3, 1920 - November 8, 2011",
   text="Martin-Dugger Funeral Home and Cremation Services: Official Obituary of Ora Bell Leach, December 3, 1920 - November 8, 2011.\n\nOnly the dates were rendered when the page was read; the obituary text itself was not available. If the family has a copy of Ora's obituary, it can be added here."),
 'S-FAG-ORA': dict(year='2011', date='Find a Grave memorial', place=None, people=['P-ORA'],
   excerpt="Find a Grave memorial 102823291, Ora Bell Leach (cited by WikiTree; not read directly).",
   text="Find a Grave memorial 102823291 for Ora Bell Leach, cited by WikiTree. The page could not be read during research, so no burial details are taken from it."),
 'S-MARR-G': dict(year='1939', date='County marriage index', place='Roger Mills County, Oklahoma', people=['P-JOHN','P-ORA'],
   excerpt="LEACH, John S. & CAFFEY, Ora Bell - 1939", text=None),
 'S-MARR-GC': dict(year='1904', date='County marriage index', place='Roger Mills County, Oklahoma', people=['P-JIM','P-MYRTLE'],
   excerpt="CAFFEY, James J. & KEPLEY, Myrtle - 1904", text=None),
 'S-MARR-B': dict(year='1939', date='County marriage index', place='Roger Mills County, Oklahoma', people=['P-ORA','P-JOHN','P-ETHEL'],
   excerpt="CAFFEY, Ora Bell & LEACH, John S. - 1939", text=None),
 'S-MARR-K': dict(year='1904', date='County marriage index', place='Roger Mills County, Oklahoma', people=['P-MYRTLE','P-JIM'],
   excerpt="KEPLEY, Myrtle & CAFFEY, James J. - 1904", text=None),
 'S-BLOG': dict(year='2012', date='May 28, 2012', place='Strong City, Oklahoma', people=['P-ORA'],
   excerpt="Each time I went to Strong City on Memorial Day I was surprised to find our family graves (Guernseys and Andersons) already decorated with flowers and American flags for our veteran kinsfolk.",
   text="\"MEMORIAL DAY IN STRONG CITY\", posted May 28, 2012 by whoismygrandaddy.\n\nEach time I went to Strong City on Memorial Day I was surprised to find our family graves (Guernseys and Andersons) already decorated with flowers and American flags for our veteran kinsfolk. It was a few years ago I discovered who the nice ...\n\nPer the Phase 1 research notes, the post goes on to identify Ora Bell, and records a story from her family: at \"one small country cemetery, where her grandfather was buried, she could not find his stone, so she just decorated every grave there\". Per Nelda Davis (quoted in the blog), Ora Bell \"had placed three stones for persons who did not have a marker.\" A photo is captioned \"Ora Bells family grave stones\"."),
 'S-FRED': dict(year='2000', date='Grave record', place='Strong City Cemetery, Oklahoma', people=['P-FRED'],
   excerpt="Fred Spencer Leach is recorded as buried at Strong City Cemetery in Cheyenne, Oklahoma. Military branch: US NAVY. Birth: Jan 28 1940. Death: Mar 18 2000.", text=None),
 'S-ROB-OBIT': dict(year='1968', date='Sep 11, 1968 (Cheyenne Star)', place='Cheyenne, Oklahoma', people=['P-JOHN'],
   excerpt="Survivors are her step-daughters ... a son, John Leach, Hollis; stepsons ...", text=None, lead=True),
 'S-CHEY-L': dict(year='1935', date='Cemetery listing', place='Cheyenne Cemetery, Roger Mills Co., OK', people=[],
   excerpt="LEACH, Frederick O. \"Daddy\" 1850 - 1935 / LEACH, Maggie Callahan 02OCT1878 - 11SEP1968 Wife of Frederick O.",
   text="Cheyenne Cemetery \"L\" listing (OKGenWeb):\n\nLEACH, Frederick O. \"Daddy\" 1850 - 1935\nLEACH, Maggie Callahan 02OCT1878 - 11SEP1968 Wife of Frederick O.", lead=True),
 'S-CHEY2': dict(year='1968', date='Cemetery transcription', place='Cheyenne Cemetery, Roger Mills Co., OK', people=[],
   excerpt="Leach-Robinson, Margaret Louise \"Maggie\" Callahan 10/2/1878 - 9/11/1968, W of Frederick Leach, W of William Robinson",
   text="Cheyenne Cemetery, Roger Mills County (okcemeteries.net):\n\nLeach-Robinson, Margaret Louise \"Maggie\" Callahan 10/2/1878 - 9/11/1968, W of Frederick Leach, W of William Robinson\nLEACH, Frederick Osburn 9/24/1850 - 5/19/1935", lead=True),
 'S-RUN': dict(year='1892', date='Land Runners/Sooners list', place='Roger Mills County, Oklahoma Territory', people=['P-JIM','P-JDC','P-SHELL'],
   excerpt="Caffey, Andrew Jackson, Jr., John Durham, Rochelle \"Shell\" ... Leach, F.O.", text=None),
 'S-NEWS': dict(year='1911', date='Cheyenne Star / Sunbeam 1901-1918', place='Cheyenne, Oklahoma', people=[],
   excerpt="Mentions of F.O. / Fredrick O. Leach as a Cheyenne-area homesteader, juror, Mason, township clerk and county assessor (appointed 1911).",
   text="Cheyenne Star / Sunbeam newspaper transcriptions, 1901-1918 (OKGenWeb). Mentions of F.O. / Fredrick O. Leach show him as a Cheyenne-area homesteader, juror, Mason, township clerk and county assessor (appointed 1911). Relevant only to the unconfirmed lead about John S. Leach's parents.", lead=True),
 'S-GANTZ': dict(year='1934', date='Oct 2, 1934', place='Scout Circus, Weatherford, Oklahoma', people=['P-JOHN'],
   excerpt="Second - Bobbie Higgins, Lloyd Martin, J.E. Taylor, Johnny Leach, J.N. Cross, Orval Watson",
   text="Mounted Boy Scout Troop #108 photo list, Scout Circus, Weatherford, Oklahoma, October 2, 1934:\n\nTop Row-John Dunn, Brian Wesner, Jack Drake, Salyer Horton, Mickey Hall, Perry Bradshaw, C.E. Pyatt, Scout Master\nSecond - Bobbie Higgins, Lloyd Martin, J.E. Taylor, Johnny Leach, J.N. Cross, Orval Watson\n...\n\nThe \"Johnny Leach\" listed could be John S. Leach (age 13) but this is not confirmed.", lead=True),
 'S-SHELL': dict(year='1913', date='Oct 23, 1913 (Cheyenne Star)', place='Roger Mills County, Oklahoma', people=['P-SHELL','P-JDC','P-JIM'],
   excerpt="He leaves a wife and seven children and two brothers, John and Jim Caffey besides his many friends to mourn his loss.", text=None),
}
TXT_FILES = {
 'S-RW-JIM':'rw_fam11675.html.txt','S-RW-AJ':'rw_fam08581.html.txt','S-RW-AJ1':'rw_fam08561.html.txt','S-RW-WHC':'rw_fam02328.html.txt',
 'S-RW-JC7':'rw_fam02137.html.txt','S-RW-JC8':'rw_fam01616.html.txt','S-RW-MC':'rw_fam01623.html.txt','S-RW-JC10':'rw_fam02675.html.txt',
 'S-RW-KEP':'rw_fam12591.html.txt','S-RW-SPELL':'rw_fam11559.html.txt','S-RW-DAVIS':'rw_fam14078.html.txt','S-JIM-OBIT':'caffeyaj_obit.html.txt',
 'S-SC-CEM':'strongcity_okcem.html.txt','S-SC-CEM2':'rogerm_cemeteries_strongcity.txt','S-MARR-G':'rogerm_marriages_grooms_l_.html.txt',
 'S-MARR-GC':'rogerm_marriages_grooms_c.html.txt','S-MARR-B':'rogerm_marriages_brides_c-2.html.txt','S-MARR-K':'rogerm_marriages_brides_k-2.html.txt',
 'S-FRED':'findgrave_fred.html.txt','S-RUN':'rogerm_landrunners.html.txt','S-SHELL':'rogerm_obituaries_caffey-shell-2.html.txt',
}
def clean_txt(path):
    t = open('/workspace/ft-src/' + path, errors='ignore').read()
    t = t.split('RootsWeb is funded')[0]
    lines = [l.strip() for l in t.split('\n')]
    return '\n'.join(l for l in lines if l)
def filter_lines(txt, keys):
    out = []
    for l in txt.split('\n'):
        if any(k.lower() in l.lower() for k in keys): out.append(l)
    return '\n'.join(out)

artifacts = []
for sid, s in SRC.items():
    if sid == 'S-KB-BDAY':   # contains a living person's birth date; not published
        continue
    m = ART_META.get(sid, {})
    text = m.get('text')
    if text is None and sid in TXT_FILES:
        text = clean_txt(TXT_FILES[sid])
        if sid in ('S-SC-CEM', 'S-SC-CEM2'):
            text = "Strong City Cemetery listings for the Caffey, Horstkoetter and Leach families:\n\n" + filter_lines(text, ['CAFFEY', 'HORSTKOETTER', 'LEACH', 'Myrtle', 'Ethel', 'Fred Spencer', 'John S.', 'Son of Jim', 'Jim', 'John D'])
        if sid.startswith('S-MARR'):
            text = "Roger Mills County marriage index entries:\n\n" + filter_lines(text, ['LEACH', 'CAFFEY', 'KEPLEY'])
        if sid == 'S-RUN':
            text = "Land Runners/Sooners, Cheyenne-Arapaho Land Run (OKGenWeb), family entries:\n\n" + filter_lines(text, ['Caffey', 'Leach', 'Kepley'])
    artifacts.append({
        "id": sid, "title": s['title'].replace('\\"', '"'), "type": stype(s['type']), "sourceType": s['type'],
        "year": m.get('year'), "date": m.get('date'), "place": m.get('place'),
        "excerpt": m.get('excerpt'), "text": text or m.get('excerpt'),
        "url": s.get('url'), "archive": s.get('archive'),
        "people": m.get('people', []), "lead": m.get('lead', False),
        "provenance": "Saved during Phase 1 research, Dec 2026." if sid in TXT_FILES or sid in ('S-KB',) else "Cited during Phase 1 research, Dec 2026."
    })

# ======================= places =======================
PLACES = [
 {"id":"PL-ULSTER","name":"Ulster, Ireland","short":"Ulster","region":"Ireland","lat":54.60,"lon":-6.70,"people":["P-JC10"],"lead":True},
 {"id":"PL-CAMBRIDGE","name":"Cambridge, Dorchester County, Maryland","short":"Cambridge","region":"Maryland","lat":38.5632,"lon":-76.0788,"people":["P-JC7","P-JC8","P-MC"]},
 {"id":"PL-ROCKINGHAM","name":"Rockingham, Guilford County, North Carolina","short":"Rockingham","region":"North Carolina","lat":36.27,"lon":-79.75,"people":["P-WHC","P-MS"],"approx":True},
 {"id":"PL-GUILFORD","name":"Guilford County, North Carolina","short":"Guilford Co.","region":"North Carolina","lat":36.08,"lon":-79.83,"people":["P-JC7","P-MB"]},
 {"id":"PL-LOWNDESBORO","name":"Lowndesboro, Alabama","short":"Lowndesboro","region":"Alabama","lat":32.2746,"lon":-86.6108,"people":["P-AJ","P-WHC"]},
 {"id":"PL-MONTGOMERY","name":"Montgomery County, Alabama","short":"Montgomery Co.","region":"Alabama","lat":32.22,"lon":-86.21,"people":["P-JC7","P-JDC"]},
 {"id":"PL-KEATCHIE","name":"Keatchie, DeSoto Parish, Louisiana","short":"Keatchie","region":"Louisiana","lat":32.1907,"lon":-93.9163,"people":["P-ALICE","P-JIM"]},
 {"id":"PL-MERCERSGAP","name":"Comanche County, Texas (Mercer's Gap, Caffey Cemetery)","short":"Mercer's Gap","region":"Texas","lat":31.95,"lon":-98.72,"people":["P-AJ","P-JIM"],"approx":True},
 {"id":"PL-BROWNWOOD","name":"Brownwood, Brown County, Texas","short":"Brownwood","region":"Texas","lat":31.7093,"lon":-98.9912,"people":["P-AJ"]},
 {"id":"PL-EDEN","name":"Eden, Texas","short":"Eden","region":"Texas","lat":31.2163,"lon":-99.8459,"people":["P-JIM"],"note":"1902 visit to parents"},
 {"id":"PL-HERMLEIGH","name":"Hermleigh, Scurry County, Texas","short":"Hermleigh","region":"Texas","lat":32.6312,"lon":-100.7504,"people":["P-ALICE"]},
 {"id":"PL-ARGENTINA","name":"Argentina","short":"Argentina","region":"South America","lat":-34.60,"lon":-58.38,"people":["P-JIM"],"note":"1903-1904 trip"},
 {"id":"PL-BOLIVAR","name":"Bolivar, Polk County, Missouri","short":"Bolivar","region":"Missouri","lat":37.6145,"lon":-93.4105,"people":["P-MYRTLE","P-RPK"]},
 {"id":"PL-STRONGCITY","name":"Strong City, Roger Mills County, Oklahoma","short":"Strong City","region":"Oklahoma","lat":35.6701,"lon":-99.6001,"people":["P-JIM","P-MYRTLE","P-ORA","P-JOHN","P-FRED","P-ETHEL","P-JDC"]},
 {"id":"PL-CHEYENNE","name":"Cheyenne, Roger Mills County, Oklahoma","short":"Cheyenne","region":"Oklahoma","lat":35.6106,"lon":-99.6709,"people":["P-JIM","P-MYRTLE","P-JOHN"],"note":"1904 marriage place; John sheriff here 'at one time'"},
 {"id":"PL-HAMMON","name":"Kiowa Cemetery, south of Hammon, Roger Mills County, Oklahoma","short":"Kiowa Cem.","region":"Oklahoma","lat":35.58,"lon":-99.38,"people":["P-RPK"],"approx":True},
 {"id":"PL-ELKCITY","name":"Elk City, Beckham County, Oklahoma","short":"Elk City","region":"Oklahoma","lat":35.4120,"lon":-99.4043,"people":["P-MYRTLE","P-RPK"]},
 {"id":"PL-ALLEN","name":"Allen, Oklahoma","short":"Allen","region":"Oklahoma","lat":34.8812,"lon":-96.4142,"people":["P-RPK"],"note":"Kepley family moved here in 1894"},
 {"id":"PL-HOLLIS","name":"Hollis, Harmon County, Oklahoma","short":"Hollis","region":"Oklahoma","lat":34.6853,"lon":-99.9126,"people":["P-ORA"],"note":"Residence 1971"},
 {"id":"PL-WELLSTON","name":"Wellston, Lincoln County, Oklahoma","short":"Wellston","region":"Oklahoma","lat":35.6901,"lon":-97.0628,"people":["P-ORA"],"note":"Death place 2011"},
 {"id":"PL-BRISTOW","name":"Bristow, Creek County, Oklahoma","short":"Bristow","region":"Oklahoma","lat":35.8306,"lon":-96.3911,"people":["P-CAROL"]},
]
PLACE_OF = {  # map free-text place strings in events to place ids (substring match, first hit wins)
 "Cambridge":"PL-CAMBRIDGE","Rockingham":"PL-ROCKINGHAM","Guilford":"PL-GUILFORD","Lowndesboro":"PL-LOWNDESBORO",
 "Lowndes County":"PL-LOWNDESBORO","Keatchie":"PL-KEATCHIE","Louisiana":"PL-KEATCHIE","Comanche County, Texas":"PL-MERCERSGAP",
 "Roger Mills County, Oklahoma Territory":"PL-STRONGCITY","Eden":"PL-EDEN","Allen":"PL-ALLEN","Argentina":"PL-ARGENTINA","Cheyenne":"PL-CHEYENNE",
 "Brownwood":"PL-BROWNWOOD","Strong City":"PL-STRONGCITY","Elk City":"PL-ELKCITY","Wellston":"PL-WELLSTON","Bolivar":"PL-BOLIVAR",
 "Hermleigh":"PL-HERMLEIGH","Montgomery County, Alabama":"PL-MONTGOMERY","Bristow":"PL-BRISTOW","Hollis":"PL-HOLLIS",
 "Roger Mills County, Oklahoma":"PL-CHEYENNE","Polk County, Missouri":"PL-BOLIVAR",
}
def place_id(s):
    if not s: return None
    for k, v in PLACE_OF.items():
        if k.lower() in s.lower(): return v
    return None

# ======================= people =======================
def lifespan(p):
    if p['id'] in LIVING: return ""
    b = yr((p.get('birth') or {}).get('date')); d = yr((p.get('death') or {}).get('date'))
    if p['id'] == 'P-AJ': d = '1905'
    if not b and not d: return ""
    return f"{b or ''}–{d or ''}" if (b or d) else ""

out_people = []
for pid, p in people.items():
    living = pid in LIVING
    uncertain = p.get('confidence') == 'uncertain'
    q = {
      "id": pid, "name": p['name'], "short": SHORT.get(pid, p['name']),
      "generation": p.get('generation'), "relation": p.get('relation_to_max'),
      "branch": branch_of(pid), "living": living,
      "confidence": p.get('confidence', 'verified'),
      "inMainTree": not uncertain,
      "ancestor": p.get('ancestor', True) if pid not in ('P-CAROL','P-FRED','P-JYMAY','P-JENNIFER','P-ETHEL','P-INFANT','P-CAROLINE','P-JDC','P-SHELL') else False,
      "parents": parents.get(pid, []), "spouses": spouses.get(pid, []), "children": children.get(pid, []),
      "bio": BIOS.get(pid, ""), "sources": [s for s in p.get('sources', []) if s != 'S-KB-BDAY'],
      "notes": [], "questions": [], "events": [],
    }
    if not living:
        b = p.get('birth') or {}; d = p.get('death') or {}
        q["birth"] = {"date": fmt(b.get('date')), "place": b.get('place')} if b else None
        q["death"] = {"date": fmt(d.get('date')), "place": d.get('place'), "note": d.get('note')} if d else None
        if pid == 'P-AJ':
            q["death"] = {"date": "1905", "place": d.get('place'), "note": d.get('note')}
        q["burial"] = (p.get('burial') or {}).get('place')
        q["years"] = lifespan(p)
        for k in ('military','occupation','migration','residences','nickname','alt_spellings','maiden'):
            if p.get(k): q[k] = p[k]
        q["notes"] = list(p.get('notes', []))
        if p.get('confidence_note'): q["notes"].append("Confidence: " + p['confidence_note'])
        if p.get('marriage'):
            mm = p['marriage']; q["marriages"] = [{"date": fmt(mm.get('date')), "place": mm.get('place'), "spouse": mm.get('spouse')}]
        if p.get('marriages'):
            q["marriages"] = [{"date": fmt(mm.get('date')), "place": mm.get('place'), "spouse": mm.get('spouse')} for mm in p['marriages']]
    else:
        q["years"] = ""
        if pid == 'P-JYMAY':
            q["spouses"] = []
            q["spouseNames"] = [p.get('spouse')] if p.get('spouse') else []
            q["livingNote"] = "Living status unknown; shown by name only."
    if pid == 'P-JOHN':
        q["questions"] = ["Who were John's parents, and where was he born?", "Was John's middle name Spencer?", "What were his WW II service details?"]
    if pid == 'P-ORA':
        q["questions"] = ["Where is Ora buried?", "Does the family have her obituary text?"]
    if pid == 'P-ROBERT':
        q["questions"] = ["What do you remember of your parents, John and Ora?", "Are there Leach-side photos, a Bible, or obituaries in the family?"]
    if pid == 'P-JYMAY':
        q["questions"] = ["Is Jymay the aunt this archive is meant to be shared with?"]
    q["siblings"] = []
    out_people.append(q)

P = {q['id']: q for q in out_people}
for q in out_people:
    sib = []
    for par in q['parents']:
        for c in children.get(par, []):
            if c != q['id'] and c not in sib: sib.append(c)
    mine = set(q['parents'])
    full = [x for x in sib if set(parents.get(x, [])) == mine or len(mine) < 2]
    half = [x for x in sib if x not in full]
    if q['id'] == 'P-JIM': half = ['P-JDC', 'P-SHELL']
    q['siblings'] = full
    q['halfSiblings'] = half

for q in out_people:
    for c in q['children']:
        for par in P[c]['parents']:
            if par != q['id'] and par not in q['spouses'] and P[par].get('confidence') != 'uncertain' and q.get('confidence') != 'uncertain':
                q['spouses'].append(par)
spouses.setdefault('P-AJ', [])
if 'P-CAROLINE' not in spouses['P-AJ']: spouses['P-AJ'].insert(0, 'P-CAROLINE')
spouses['P-CAROLINE'] = ['P-AJ']
# spouse name links for non-person spouses
P['P-JYMAY']['spouseNames'] = ["Billie Leroy Davis"]
P['P-ETHEL']['spouseNames'] = ["John Joseph Herman Horstkoetter"]
P['P-AJ']['spouseIds'] = ['P-CAROLINE', 'P-ALICE']
P['P-CAROLINE']['spouseIds'] = ['P-AJ']

# ======================= events =======================
events = []
def add_ev(date, pid, typ, desc, place=None, sources=None, conf='verified', sort=None, lead=False):
    events.append({"id": f"E{len(events)+1:02d}", "date": date, "sort": sort or date, "person": pid, "type": typ,
                   "description": desc, "place": place, "placeId": place_id(place), "sources": sources or [],
                   "confidence": conf, "lead": lead})

for e in R['events']:
    pid = e.get('person')
    if pid in LIVING:   # no dated events for living people
        continue
    if e.get('description', '').startswith("Carol"):
        pid = 'P-CAROL'
    d = e['date']
    sort = d
    if d == 'c.1873': sort = '1873'
    if d == '1903-1904': sort = '1903'
    if d == '1941-1945': sort = '1941'
    desc = e.get('description')
    if not desc:
        nm = people[pid]['name'] if pid else ''
        desc = {'birth': f"{nm} born", 'death': f"{nm} died"}.get(e['type'], e['type'])
    if e['type'] == 'death' and pid == 'P-AJ':
        desc = "Andrew Jackson Caffey died (May 14 per Max's note, or Apr 14 per RootsWeb)"
    conf = e.get('confidence', 'verified')
    add_ev(fmt(d) if re.match(r'^\d{4}-\d{2}-\d{2}$', d) else d, pid, e['type'], desc, e.get('place'), e.get('sources'), conf, sort)

extra = [
 ("1752","P-JC7","birth","John Caffey born (Alabama archives extract: 1751 or 1752)","Cambridge, Dorchester County, Maryland",["S-RW-JC7"],"probable"),
 ("1778","P-MB","marriage","Mary Buchanan married John Caffey","Cambridge, Dorchester County, Maryland",["S-RW-JC7"],"probable"),
 ("1795","P-JC7","migration","Moved from Maryland to Guilford County, North Carolina (per the narrative on RootsWeb)","Guilford County, North Carolina",["S-RW-JC7"],"probable"),
 ("1793","P-WHC","birth","William Hooper Caffey born","Rockingham, Guilford County, North Carolina",["S-RW-WHC"],"probable"),
 ("1796","P-MS","birth","Mary (Shellcoat) Shelcott born","Rockingham, Guilford County, North Carolina",["S-RW-WHC"],"probable"),
 ("1818","P-WHC","marriage","William Hooper Caffey married Mary (Shellcoat) Shelcott","North Carolina",["S-RW-WHC"],"probable"),
 ("1817","P-MB","death","Mary (Buchanan) Caffey died","Guilford County, North Carolina",["S-RW-JC7"],"probable"),
 ("1826","P-JC7","death","John Caffey died on August 19 (1826 per the family page; 1828 per the Alabama archives extract)","Montgomery County, Alabama",["S-RW-JC7"],"probable"),
 ("1825","P-JC7","other","Among the Revolutionary veterans who greeted Lafayette on his visit to Montgomery","Montgomery County, Alabama",["S-RW-JC7"],"probable"),
 ("1849","P-AJ","marriage","A.J. Caffey married Caroline Cornelia Graves (Dec 6, 1849)","Lowndes County, Alabama",["S-RW-AJ1"],"verified"),
 ("1864","P-CAROLINE","death","Caroline Cornelia (Graves) Caffey died of a rattlesnake bite (Jul 10, 1864)",None,["S-RW-AJ1"],"verified"),
 ("1858","P-JDC","birth","John Durham Caffey born (Aug 8, 1858)","Montgomery County, Alabama",["S-RW-AJ1"],"verified"),
 ("1860","P-SHELL","birth","James Rochelle \"Shell\" Caffey born (Aug 10, 1860)","Louisiana",["S-RW-AJ1"],"verified"),
 ("1859","P-RPK","birth","Robert Preston Kepley born (Mar 2, 1859)","Polk County, Missouri",["S-RW-KEP"],"probable"),
 ("1882","P-RPK","marriage","Robert Kepley married Elizabeth Williams","Polk County, Missouri",["S-RW-KEP"],"probable"),
 ("1889","P-RPK","migration","Moved from Missouri to Texas",None,["S-RW-KEP"],"probable"),
 ("1894","P-RPK","migration","Moved to Allen, Oklahoma","Allen, Oklahoma",["S-RW-KEP"],"probable"),
 ("1908","P-EW","death","Elizabeth (Williams) Kepley died (Jan 20, 1908)",None,["S-RW-KEP"],"probable"),
 ("1909","P-ETHEL","birth","Ethel Alice Caffey born (Oct 24, 1909)",None,["S-KB"],"verified"),
 ("1913","P-SHELL","death","James Rochelle \"Shell\" Caffey died (Cheyenne Star obituary Oct 23, 1913)","Roger Mills County, Oklahoma",["S-SHELL"],"verified"),
 ("1934","P-ALICE","death","Alice (Spell) Caffey died (Oct 31, 1934)","Hermleigh, Scurry County, Texas",["S-RW-AJ","S-KB"],"verified"),
 ("1934","P-JDC","death","John Durham Caffey died (Jun 1, 1934)","Strong City, Oklahoma",["S-RW-AJ1"],"verified"),
 ("1961","P-RPK","death","Robert Preston Kepley died at his home, aged 102 (Oct 18, 1961)","Elk City, Oklahoma",["S-RW-KEP"],"probable"),
 ("1975","P-ETHEL","death","Ethel Alice (Caffey) Horstkoetter died (Sep 29, 1975)","Strong City, Oklahoma",["S-RW-JIM"],"verified"),
 ("1904","P-JIM","migration","Returned to Oklahoma from the trip to Argentina (winter, early 1904)","Roger Mills County, Oklahoma",["S-KB"],"verified"),
]
for x in extra:
    add_ev(x[0], x[1], x[2], x[3], x[4], x[5], x[6])

def skey(e):
    s = str(e['sort'])
    m = re.match(r'^(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?', s)
    if not m: return (9999, 0, 0)
    return (int(m.group(1)), int(m.group(2) or 0), int(m.group(3) or 0))
events = [e for e in events if not (e['person'] == 'P-ETHEL' and e['date'] == '1909')]
events = [e for e in events if not (e['person'] == 'P-MB' and e['type'] == 'marriage')]
for e in events:
    if e['person'] == 'P-JC7' and e['type'] == 'marriage': e['people'] = ['P-JC7', 'P-MB']; e['description'] = 'John Caffey married Mary Buchanan'
for e in events:
    if e['person'] is None and e['type'] == 'marriage':
        if 'Alice' in e['description']: e['person'] = 'P-AJ'; e['people'] = ['P-AJ', 'P-ALICE']
        elif 'Myrtle' in e['description']: e['person'] = 'P-JIM'; e['people'] = ['P-JIM', 'P-MYRTLE']
        elif 'Ora' in e['description']: e['person'] = 'P-JOHN'; e['people'] = ['P-JOHN', 'P-ORA']
    if e['person'] in ('P-JOHN', 'P-FRED') and e['type'] in ('death', 'military'): e['placeId'] = 'PL-STRONGCITY'; e['place'] = e['place'] or 'Strong City Cemetery, Roger Mills County, Oklahoma'
    if e['person'] == 'P-JOHN' and e['type'] == 'death': e['description'] = 'John S. Leach died; buried in Strong City Cemetery'
    if e['person'] == 'P-CAROL': e['placeId'] = 'PL-BRISTOW'; e['place'] = 'Bristow, Oklahoma'
    if e['person'] == 'P-JIM' and e['type'] == 'travel' and 'Eden' in e['description']: e['place'] = 'Eden, Texas'; e['placeId'] = 'PL-EDEN'
    if e['person'] == 'P-JIM' and e['type'] == 'travel' and 'Argentina' in e['description']: e['place'] = 'Argentina'; e['placeId'] = 'PL-ARGENTINA'
    if e['person'] == 'P-JIM' and e['date'] == 'c.1873': e['place'] = 'Comanche County, Texas'; e['placeId'] = 'PL-MERCERSGAP'
    e.setdefault('people', [e['person']] if e['person'] else [])
events.sort(key=skey)
for i, e in enumerate(events): e['id'] = f"E{i+1:02d}"
for e in events:
    for pid in e['people']:
        if pid in P and e['id'] not in P[pid]['events']: P[pid]['events'].append(e['id'])

# ======================= stories (curated timeline chapters) =======================
stories = [
 {"year":"1752","title":"A Maryland birth","people":["P-JC7"],"places":["PL-CAMBRIDGE"],"sources":["S-RW-JC7"],"confidence":"probable",
  "text":"John Caffey was born in 1752 (an Alabama archives extract says 1751 or 1752) in Cambridge, Dorchester County, Maryland, on the eastern shore. Five generations later his descendants would be among the Caffeys of Strong City, Oklahoma."},
 {"year":"1776","title":"A private in the Maryland Line","people":["P-JC7"],"places":["PL-CAMBRIDGE"],"sources":["S-RW-JC7"],"confidence":"probable",
  "text":"On February 23, 1776, John enlisted as a private in Capt. Thomas Woolford's 6th Independent Maryland Company at Cambridge. Tradition says he was wounded at Bunker Hill, fought at Germantown and Monmouth, and later served with the North Carolina militia at Eutaw Springs and at Yorktown."},
 {"year":"1778","title":"Marriage to Mary Buchanan","people":["P-JC7","P-MB"],"places":["PL-CAMBRIDGE"],"sources":["S-RW-JC7"],"confidence":"probable",
  "text":"John married Mary Buchanan of Virginia in 1778 at Cambridge, Maryland. After living in Maryland for a while, the family moved to Guilford County, North Carolina; the narrative dates the move to 1795."},
 {"year":"1817","title":"North Carolina to Alabama","people":["P-JC7","P-MB","P-WHC"],"places":["PL-GUILFORD","PL-MONTGOMERY"],"sources":["S-RW-JC7"],"confidence":"probable",
  "text":"Mary died in 1817 in Guilford County, North Carolina. That year John, then aged 66, left North Carolina with sons to pioneer in newly opened lands in Alabama. In 1825 he was among the old veterans who greeted Lafayette in Montgomery; the reunion was said to be \"truly moving\"."},
 {"year":"1826","title":"A planter's family in Lowndesboro","people":["P-WHC","P-MS","P-AJ"],"places":["PL-LOWNDESBORO"],"sources":["S-RW-WHC","S-KB"],"confidence":"verified",
  "text":"William Hooper Caffey and Mary (Shellcoat) Shelcott, \"both natives of North Carolina\", had removed to Montgomery County, Alabama. Their son Andrew Jackson Caffey was born August 21, 1826 in Lowndesboro. Hooper died there on December 30, 1836."},
 {"year":"1865","title":"Louisiana and Alice Spell","people":["P-AJ","P-ALICE","P-CAROLINE"],"places":["PL-KEATCHIE"],"sources":["S-KB","S-RW-AJ","S-RW-AJ1"],"confidence":"verified",
  "text":"A.J.'s first wife, Caroline Cornelia Graves, died in 1864. On October 17, 1865 he married Alice Spell in Louisiana. Their son Andrew Jackson \"Jim\" Caffey Jr. was born August 3, 1868 in Keatchie, DeSoto Parish, Louisiana."},
 {"year":"1873","title":"West to Comanche County, Texas","people":["P-JIM","P-AJ","P-ALICE"],"places":["PL-KEATCHIE","PL-MERCERSGAP"],"sources":["S-KB"],"confidence":"verified",
  "text":"Around 1873, when Jim was five, the family moved from Louisiana to Comanche County, Texas, where his father farmed. As a young man Jim worked as a cowboy on the NVN, Turkey Track, Adobe and N Bar N ranches and helped drive herds to the Texas panhandle and to Montana."},
 {"year":"1892","title":"The Cheyenne-Arapaho Land Run","people":["P-JIM","P-JDC","P-SHELL"],"places":["PL-STRONGCITY"],"sources":["S-KB","S-RUN","S-JIM-OBIT"],"confidence":"verified",
  "text":"On April 19, 1892, Jim took part in the Cheyenne-Arapaho Land Run and made his claim in Roger Mills County on land between his half-brothers John Durham and Shell, who were already there. His obituary says he \"came to Roger Mills County in 1892 and had resided in this county most of the time since.\""},
 {"year":"1903","title":"Jim's trip to Argentina","people":["P-JIM"],"places":["PL-ARGENTINA"],"sources":["S-KB"],"confidence":"verified",
  "text":"In 1903-1904 Jim made a trip to South America, into Argentina. It was winter in Oklahoma when he left in early 1903 and winter again when he returned in early 1904."},
 {"year":"1904","title":"Jim and Myrtle marry in Cheyenne","people":["P-JIM","P-MYRTLE","P-RPK"],"places":["PL-CHEYENNE","PL-BOLIVAR"],"sources":["S-KB","S-RW-JIM","S-MARR-GC"],"confidence":"verified",
  "text":"On December 8, 1904, Jim married Myrtle Mae Kepley, who had been born December 4, 1882 in Bolivar, Polk County, Missouri. They developed their homestead, first living in a half-dugout (sod) house and later building a two-room house."},
 {"year":"1920","title":"Ora Bell is born in Strong City","people":["P-ORA","P-JIM","P-MYRTLE","P-ETHEL"],"places":["PL-STRONGCITY"],"sources":["S-KB","S-WT-ORA","S-RW-JL"],"confidence":"verified",
  "text":"Ora Bell Caffey was born December 3, 1920 in Strong City, the youngest daughter of Jim and Myrtle. Her sister Ethel had been born in 1909; a baby brother died in infancy."},
 {"year":"1939","title":"John and Ora Bell marry","people":["P-JOHN","P-ORA"],"places":["PL-CHEYENNE"],"sources":["S-MARR-G","S-MARR-B","S-RW-JL"],"confidence":"verified",
  "text":"The Roger Mills County marriage index lists \"LEACH, John S. & CAFFEY, Ora Bell - 1939\". John had been born June 9, 1921. Their children were Fred Spencer, Jymay Marie and Robert Andrew."},
 {"year":"1941","title":"A World War II veteran","people":["P-JOHN","P-FRED"],"places":["PL-STRONGCITY"],"sources":["S-SC-CEM2","S-FRED"],"confidence":"verified",
  "text":"John's stone in Strong City Cemetery reads \"Hus of Ora Belle Vet WW II\". His son Fred Spencer Leach later served in the US Navy."},
 {"year":"1950","title":"Jim Caffey dies at home","people":["P-JIM","P-ORA","P-MYRTLE"],"places":["PL-STRONGCITY"],"sources":["S-JIM-OBIT"],"confidence":"verified",
  "text":"Jim died at his home near Strong City on April 23, 1950, after an illness of 4 1/2 years. His obituary names his surviving daughters, including \"Mrs. Johnny Leach of Strong City\"."},
 {"year":"1984","title":"John S. Leach","people":["P-JOHN"],"places":["PL-STRONGCITY"],"sources":["S-SC-CEM2","S-RW-JL"],"confidence":"verified",
  "text":"John S. Leach died April 2, 1984 and is buried in Strong City Cemetery. A RootsWeb family page notes he was \"Sheriff in Cheyenne, Ok, at one time.\""},
 {"year":"2011","title":"Ora Bell remembered","people":["P-ORA"],"places":["PL-WELLSTON","PL-STRONGCITY"],"sources":["S-MD-ORA","S-WT-ORA","S-BLOG"],"confidence":"verified",
  "text":"Ora Bell (Caffey) Leach died November 8, 2011 in Wellston, Lincoln County, Oklahoma. A 2012 blog recalls how she decorated family graves at Strong City every Memorial Day, and tells of one small country cemetery where, unable to find her grandfather's stone, \"she just decorated every grave there\"."},
]

leads = [dict(u) for u in R['uncertain_leads']]
gaps = R['gaps_for_family']

summary = {
 "title": "The Leach & Caffey Family",
 "subtitle": "From Colonial Maryland & the 1892 Land Run to Oklahoma",
 "chapters": [
  {"id":"intro","title":"Introduction & How to Use This Archive","blocks":[
    "This archive traces one line of the Leach family: Max Leach, his father Robert, and Robert's parents, John S. Leach and Ora Bell Caffey. From Ora Bell it follows the Caffey family back through Louisiana, Texas, Alabama and North Carolina to colonial Maryland, and the Kepley family back to Missouri.",
    "Use the tabs at the bottom to move between five views. **Tree** shows the ancestors as a fan chart; click any name to open that person's card, with their story, family, sources and notes. **Artifacts** collects the records behind the tree. **Timeline** lays out the story in order. **Places** maps where the family lived. **Summary** is this chapter-by-chapter history.",
    "Every fact here comes from a cited record. A solid **Verified** badge marks facts supported by family records, obituaries or county indexes. A lighter **Probable** badge marks links that rest on compiled genealogies only. **Unconfirmed leads** are kept apart, in the Research Leads panel and in each person's Notes tab, and are never shown as proven.",
    "Living relatives appear by name and family relationship only, with no dates or personal details.",
    "**After Christmas.** Max has paper records, stories and pictures that are not yet digitized. When they are scanned, they can be added to data.json as new artifacts, photos and stories, and will appear in the gallery, on person cards and in the timeline. Answers from Robert and his sister can fill the open questions in the last chapter."
  ]},
  {"id":"john-ora","title":"John S. Leach & Ora Bell Caffey","blocks":[
    "John S. Leach was born June 9, 1921.[^S-RW-JL][^S-SC-CEM2] Ora Bell Caffey was born December 3, 1920 in Strong City, Roger Mills County, Oklahoma.[^S-KB][^S-WT-ORA] They married in 1939; the county marriage index lists \"LEACH, John S. & CAFFEY, Ora Bell - 1939\".[^S-MARR-G][^S-MARR-B]",
    "John was a World War II veteran. His stone in Strong City Cemetery reads \"LEACH, John S. 09JUN1921 - 04-02-1984 Hus of Ora Belle Vet WW II\".[^S-SC-CEM2] A RootsWeb family page adds that he was \"Sheriff in Cheyenne, Ok, at one time\".[^S-RW-JL] He was called Johnny: Jim Caffey's 1950 obituary names a daughter as \"Mrs. Johnny Leach of Strong City\".[^S-JIM-OBIT]",
    "John and Ora Bell had three children: Fred Spencer Leach (1940-2000), who served in the US Navy and is buried at Strong City; Jymay Marie (Leach) Davis; and Robert Andrew Leach.[^S-RW-JL][^S-FRED][^S-SC-CEM2] Robert married Carol Ann \"Rusty\" Smith on November 21, 1969, and they had two children, Jennifer Joan and Max Andrew.[^S-CAROL]",
    "Ora lived in Strong City in 1950 and in Hollis in 1971, when her mother's obituary listed \"Ora Bell Leach of Hollis\".[^S-JIM-OBIT][^S-MYRTLE] She died November 8, 2011 in Wellston, Lincoln County, Oklahoma.[^S-MD-ORA][^S-WT-ORA] A Strong City cousin's 2012 blog remembers her decorating family graves every Memorial Day.[^S-BLOG]",
    "**The open trail for John's parents.** No record read so far names John's parents or birthplace; the RootsWeb page leaves both blank.[^S-RW-JL] One unconfirmed lead is described in the last chapter. John's 1984 obituary or death certificate would likely settle it."
  ]},
  {"id":"caffey","title":"The Caffey Line: Maryland to the 1892 Cheyenne-Arapaho Land Run","blocks":[
    "Ora Bell's father was Andrew Jackson \"Jim\" Caffey Jr., born August 3, 1868 in Keatchie, DeSoto Parish, Louisiana.[^S-KB][^S-RW-JIM] Around 1873, at age five, he moved with his family to Comanche County, Texas. He worked as a cowboy on several ranches and helped drive cattle to the Texas panhandle and herds to Montana.[^S-KB]",
    "On April 19, 1892, Jim made the Cheyenne-Arapaho Land Run.[^S-KB] His half-brothers John Durham and Shell were already in the territory, and Jim made his claim on land between them. The OKGenWeb list of land runners names \"Caffey, Andrew Jackson, Jr., John Durham, Rochelle 'Shell'\".[^S-RUN] In 1903-1904 he made a trip to Argentina.[^S-KB]",
    "Jim married Myrtle Mae Kepley on December 8, 1904 in Cheyenne.[^S-KB][^S-MARR-GC] They developed their homestead, first living in a half-dugout (sod) house and later building a two-room house.[^S-KB] Their children were a son who died in infancy, Ethel Alice (1909-1975), and Ora Bell.[^S-RW-JIM] Jim died at home near Strong City on April 23, 1950.[^S-JIM-OBIT]",
    "Jim's parents were Andrew Jackson Caffey, born August 21, 1826 in Lowndesboro, Alabama, and Alice Spell, born April 18, 1844 in Louisiana, who married on October 17, 1865.[^S-KB] A.J. farmed in Comanche County, Texas, died in 1905 in Brownwood, and is buried in Caffey Cemetery at Mercer's Gap. Alice died October 31, 1934 in Hermleigh, Texas.[^S-KB][^S-RW-AJ]",
    "Going further back, a compiled RootsWeb genealogy names A.J.'s parents as William Hooper Caffey (1793-1836), born in Rockingham, Guilford County, North Carolina, and Mary (Shellcoat) Shelcott, and Hooper's parents as the Revolutionary soldier John Caffey (born 1752, Cambridge, Maryland) and Mary Buchanan.[^S-RW-WHC][^S-RW-JC7] These links are marked Probable because no record image was read. John enlisted as a private in Capt. Thomas Woolford's 6th Independent Maryland Company on February 23, 1776.[^S-RW-JC7]"
  ]},
  {"id":"kepley","title":"The Kepley Line: Missouri to Roger Mills County","blocks":[
    "Myrtle's father was Robert Preston Kepley, born March 2, 1859 in Polk County, Missouri. He married Elizabeth Williams there in 1882.[^S-RW-KEP] Myrtle was born December 4, 1882 in Bolivar, Polk County, Missouri, \"to Robert P. and Elizabeth Kepley\".[^S-MYRTLE]",
    "Robert moved from Missouri to Texas in 1889, then in 1894 to Allen, Oklahoma, and later homesteaded near Strong City, Roger Mills County. He was a charter member of the Odd Fellows lodge in Cheyenne. He died at his home in Elk City on October 18, 1961, aged 102, and was buried in Kiowa Cemetery, south of Hammon.[^S-RW-KEP] Elizabeth died January 20, 1908.[^S-RW-KEP]",
    "Myrtle died January 17, 1971 in Elk City. Her obituary calls her \"a pioneer of Roger Mills County which she and her husband helped develop.\"[^S-MYRTLE] The Kepley link is marked Probable because it rests on RootsWeb's transcription of Robert's obituary together with Myrtle's obituary."
  ]},
  {"id":"questions","title":"Open Questions for the Family & Unconfirmed Research Leads","blocks":[
    "These questions are for Robert, his sister, and anyone who holds family papers:",
    {"list": gaps},
    "**Unconfirmed leads** (not part of the proven tree):",
    {"leads": True},
    "Date discrepancy: Max's family note gives A.J. Caffey's death as May 14, 1905, while RootsWeb gives April 14, 1905. The year is certain; the day is not.[^S-KB][^S-RW-AJ]"
  ]}
 ]
}

data = {
 "meta": {
   "title": "Leach & Caffey Family Tree",
   "root": "P-MAX",
   "generated": "2026-12-22",
   "privacy": "Living relatives (and relatives whose living status is unknown) appear by name and family relationship only.",
   "howToAdd": {
     "artifacts": "Add an object to 'artifacts' with id, title, type (Obituary, Cemetery, Marriage, RootsWeb/Genealogy, Personal Note, Historical, Photo), year, date, place, excerpt, text, url, people [ids], and optionally image (path to a scanned file in an images/ folder).",
     "photos": "Add photo artifacts with type 'Photo' and an 'image' path; they show in the gallery and on the tagged people's Story tab.",
     "stories": "Add an object to 'stories' with year, title, text, people, places and sources.",
     "people": "Add a person to 'people' and link them with parents/spouses/children ids."
   }
 },
 "branches": {
   "leach": {"label": "Leach"}, "caffey": {"label": "Caffey"}, "kepley": {"label": "Kepley"},
   "spell": {"label": "Spell / Buchanan / Davis"}, "collateral": {"label": "Family members"}
 },
 "fan": {"slots": {str(k): v for k, v in AHN.items()},
         "leadSlots": {str(k): v for k, v in AHN_LEADS.items()},
         "unknownSlots": {"8": "Parents of John S. Leach unknown", "9": "Parents of John S. Leach unknown",
                          "6": "Max's mother's line (not traced)", "7": "Max's mother's line (not traced)"}},
 "people": out_people,
 "relationships": rels_out,
 "events": events,
 "places": PLACES,
 "artifacts": artifacts,
 "stories": stories,
 "leads": leads,
 "gaps": gaps,
 "summary": summary,
}
json.dump(data, open('/workspace/family-tree-site/data.json', 'w'), ensure_ascii=False, indent=1)
print("people", len(out_people), "events", len(events), "places", len(PLACES), "artifacts", len(artifacts), "stories", len(stories))
