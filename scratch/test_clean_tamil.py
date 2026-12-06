import re

def clean_scrambled_tamil(text: str) -> str:
    # Remove scrambled legacy Tamil ASCII font strings where letters and semicolons are mixed (e.g. "Ke;ija fye;jha;Tfspy;;")
    cleaned = re.sub(r'\b[A-Za-z]+;[A-Za-z;]+\b', '', text)
    # Remove weird non-ascii or repeated special char noise
    cleaned = re.sub(r'[\u0080-\u00ff]', '', cleaned)
    # Remove isolated remnants
    cleaned = re.sub(r'\s{2,}', ' ', cleaned)
    return cleaned.strip()

raw = "1. The Candidates who are not holding any seats are only eligible to participate in this online counselling. Vw;fdNt Ke;ija fye;jha;Tfspy;; fye;J nfhz;L ,lk; fpilf;fhjth;fs; ,f;fye;jha;tpy; fye;J nfhs;s jFjpAilath;fs; Mth;. 2. Candidates who are participating the online counselling for Allied Health Care Degree Courses will have to remit a non-refundable amount of Rs.250/- through online as a processing fee, via Debit Card/Credit Card/Net Banking. Ïizajstêahf fyªjhŒéš g§FbgWgt®fŸ mj‰fhd brašKiw f£lzkhf %ghŒ ÏUü‰W I«gij t§»¡F gz« brY¤J« ÏizaKf¥ò _y« Ïizajs¤Âš brY¤jnt©L«. ROUND Process From Date & Time To Date & Time RANK TOTAL MARK STRAY Registration/ Payment, Choice Filling & Locking 09-11-2026 @ 10:00 A.M. 10-11-2026 @ 05:00 P.M. FROM GR 1 TO GR 65475 FROM 200.00 TO 75.50 Declaration of Result 11-11-2026 Download of Provisional Allotment Order 11-11-2026 till 15-11-2026 03.00 P.M., Reporting Date & Time On or Before 15-11-2026 upto 05.00 P.M."

print("CLEANED:\n", clean_scrambled_tamil(raw))

