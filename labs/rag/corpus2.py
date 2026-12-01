from corpus import DOCS as BASE
DOCS = {k: v for k, v in BASE.items() if k != "PW-AP-v2"}      # current versions only for this experiment
DOCS["PW-AB-v1"] = ("Arogya Basic Policy Wording", "v1", "2025-06-01", None, [
 ("2.1", "Coverage. The policy covers inpatient hospitalisation for treatment lasting more than 24 consecutive hours, including room charges and medicines."),
 ("3.1", "Room rent limit. Room rent is payable up to 0.5 percent of the sum insured per day, subject to a maximum of 5000 rupees per day."),
 ("3.2", "ICU charges. Intensive care unit charges are payable up to 1 percent of the sum insured per day."),
 ("4.1", "Waiting periods. Pre-existing diseases are covered after 48 months of continuous coverage."),
 ("6.2", "Reimbursement claims. Documents must be submitted within 15 days of discharge, including the discharge summary and final bill."),
 ("7.1", "Co-payment. All insured persons bear a co-payment of 20 percent of each admissible claim, irrespective of age."),
])
DOCS["PW-FF-v1"] = ("Arogya Family Floater Policy Wording", "v1", "2026-02-01", None, [
 ("2.1", "Floater sum insured. The sum insured is shared by all family members covered under the policy and can be used by one or more members in a policy year."),
 ("3.1", "Room rent limit. There is no room rent limit for single private AC rooms; higher categories are subject to proportionate deduction."),
 ("4.1", "Waiting periods. Pre-existing diseases are covered after 24 months of continuous coverage."),
 ("5.2", "Maternity. Maternity expenses are covered after a waiting period of 9 months, up to 50000 rupees per delivery for two deliveries."),
 ("7.1", "Co-payment. No co-payment applies for members below 60 years; members aged 60 or above bear a 10 percent co-payment."),
])
# (query, gold, category, previous_turn)
QUERIES = [
 ("Room rent limit on Arogya Basic?", "PW-AB-v1#3.1", "product", None),
 ("Room rent limit on Arogya Plus?", "PW-AP-v3#3.1", "product", None),
 ("Is there a room rent cap in the family floater?", "PW-FF-v1#3.1", "product", None),
 ("ICU charge limit for Arogya Basic", "PW-AB-v1#3.2", "product", None),
 ("Pre-existing disease waiting period for Arogya Family Floater", "PW-FF-v1#4.1", "product", None),
 ("Pre-existing disease waiting period in Arogya Basic", "PW-AB-v1#4.1", "product", None),
 ("Co-payment under Arogya Basic", "PW-AB-v1#7.1", "product", None),
 ("Co-payment under Arogya Plus for senior citizens", "PW-AP-v3#7.1", "product", None),
 ("Reimbursement document deadline for Arogya Basic", "PW-AB-v1#6.2", "product", None),
 ("What does clause 6.2 of Arogya Plus say?", "PW-AP-v3#6.2", "exact-ref", None),
 ("Arogya Plus clause 4.2", "PW-AP-v3#4.2", "exact-ref", None),
 ("Suraksha Term clause 3.1", "PW-ST-v1#3.1", "exact-ref", None),
 ("SOP 3.1 escalation rule", "SOP-CL-v1#3.1", "exact-ref", None),
 ("PED waiting period Arogya Plus", "PW-AP-v3#4.1", "acronym", None),
 ("ICU cap on Arogya Plus", "PW-AP-v3#3.2", "acronym", None),
 ("maternity cover kab se milega family floater mein?", "PW-FF-v1#5.2", "code-mixed", None),
 ("Arogya Basic mein room rent kitna milega?", "PW-AB-v1#3.1", "code-mixed", None),
 ("family floater mein co-pay hai kya 50 saal ke liye?", "PW-FF-v1#7.1", "code-mixed", None),
 ("Arogya Plus mein pehle mahine ka bukhaar claim hoga?", "PW-AP-v3#4.2", "code-mixed", None),
 ("आरोग्य बेसिक में कमरे का किराया कितना है?", "PW-AB-v1#3.1", "hi-mr", None),
 ("फैमिली फ्लोटर में मातृत्व खर्च कब कवर होता है?", "PW-FF-v1#5.2", "hi-mr", None),
 ("आरोग्य प्लस मध्ये ६१ वर्षांवरील व्यक्तींना सह-भरणा किती आहे?", "PW-AP-v3#7.1", "hi-mr", None),
 ("And what about the ICU?", "PW-AB-v1#3.2", "follow-up", "Room rent limit on Arogya Basic?"),
 ("What about for pre-existing diseases?", "PW-FF-v1#4.1", "follow-up", "Is there a co-payment in the family floater?"),
 ("And the deadline for documents?", "PW-AB-v1#6.2", "follow-up", "How do I file a reimbursement claim on Arogya Basic?"),
 ("Same question for Arogya Plus", "PW-AP-v3#3.1", "follow-up", "What is the room rent limit on Arogya Basic?"),
]
