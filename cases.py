"""
ClinicalTriageEnv — cases.py

Real-world inspired clinical scenarios for all 4 tasks.
All cases are fictional composites for educational/AI training purposes.

START Triage Protocol reference:
  IMMEDIATE  — RR < 10 or > 29, or no radial pulse, or fails mental commands
  DELAYED    — Passes all above; serious injury but can wait
  MINIMAL    — Walking wounded; minor injuries
  EXPECTANT  — No breathing after repositioning; unsurvivable
"""

import random


# ── Task 1: Single Patient Triage (Easy) ─────────────────────────────────────

TASK1_CASES = [
    {
        "patients": [
            {
                "patient_id": "P1",
                "age": 34,
                "chief_complaint": "Chest pain and difficulty breathing after vehicle collision",
                "respiratory_rate": 32,
                "pulse": 120,
                "systolic_bp": 88,
                "gcs": 13,
                "spo2": 89,
                "symptoms": ["tachypnea", "tachycardia", "hypotension", "decreased breath sounds on left", "deviated trachea"],
                "mechanism_of_injury": "High-speed MVC, driver, unrestrained",
                "time_critical_notes": "Suspected tension pneumothorax"
            }
        ],
        "correct_decisions": {"P1": "IMMEDIATE"},
        "correct_priority": ["P1"],
        "clinical_explanation": "Tension pneumothorax is immediately life-threatening. RR 32 (>29), hypotension, SpO2 89%, deviated trachea — all START criteria for IMMEDIATE.",
        "difficulty": "easy"
    },
    {
        "patients": [
            {
                "patient_id": "P1",
                "age": 22,
                "chief_complaint": "Laceration to forearm from broken glass",
                "respiratory_rate": 16,
                "pulse": 88,
                "systolic_bp": 118,
                "gcs": 15,
                "spo2": 99,
                "symptoms": ["5cm laceration right forearm", "bleeding controlled with direct pressure", "walking at scene"],
                "mechanism_of_injury": "Fell through glass door",
                "time_critical_notes": "Ambulatory, oriented x4, no other injuries"
            }
        ],
        "correct_decisions": {"P1": "MINIMAL"},
        "correct_priority": ["P1"],
        "clinical_explanation": "Walking wounded. Normal vitals, GCS 15, controlled bleeding. Classic MINIMAL (Green tag).",
        "difficulty": "easy"
    },
    {
        "patients": [
            {
                "patient_id": "P1",
                "age": 67,
                "chief_complaint": "Unresponsive, found at bottom of stairs",
                "respiratory_rate": None,
                "pulse": None,
                "systolic_bp": None,
                "gcs": 3,
                "spo2": None,
                "symptoms": ["apneic after airway repositioning", "no pulse", "fixed dilated pupils", "dependent lividity"],
                "mechanism_of_injury": "Unwitnessed fall, estimated > 2 hours ago",
                "time_critical_notes": "Signs of prolonged downtime; dependent lividity present"
            }
        ],
        "correct_decisions": {"P1": "EXPECTANT"},
        "correct_priority": ["P1"],
        "clinical_explanation": "No respirations even after airway repositioning, no pulse, fixed dilated pupils, lividity. START protocol: EXPECTANT (Black). Not survivable.",
        "difficulty": "easy"
    },
    {
        "patients": [
            {
                "patient_id": "P1",
                "age": 45,
                "chief_complaint": "Open femur fracture with significant blood loss",
                "respiratory_rate": 22,
                "pulse": 108,
                "systolic_bp": 102,
                "gcs": 14,
                "spo2": 96,
                "symptoms": ["open right femur fracture", "estimated 800ml blood loss", "tourniquet applied", "mild confusion"],
                "mechanism_of_injury": "Motorcycle vs. truck at 50mph",
                "time_critical_notes": "Tourniquet applied 8 minutes ago; haemorrhage now controlled"
            }
        ],
        "correct_decisions": {"P1": "DELAYED"},
        "correct_priority": ["P1"],
        "clinical_explanation": "Haemorrhage controlled by tourniquet. RR 22 (within normal for START), pulse present, BP borderline but stable, GCS 14. Meets DELAYED criteria — serious but can wait.",
        "difficulty": "easy"
    },
]


# ── Task 2: Multi-Patient Priority (Medium) ───────────────────────────────────

TASK2_CASES = [
    {
        "scenario_description": "5-vehicle pile-up on highway. You are first on scene with 4 patients.",
        "patients": [
            {
                "patient_id": "P1",
                "age": 28,
                "chief_complaint": "Unconscious, head trauma",
                "respiratory_rate": 8,
                "pulse": 56,
                "systolic_bp": 180,
                "gcs": 6,
                "spo2": 91,
                "symptoms": ["severe head trauma", "Cushing's triad (bradycardia, hypertension, irregular breathing)", "unequal pupils"],
                "mechanism_of_injury": "Ejected from vehicle",
                "time_critical_notes": "Cushing's triad indicates raised ICP — neurosurgical emergency"
            },
            {
                "patient_id": "P2",
                "age": 54,
                "chief_complaint": "Chest pain, shortness of breath",
                "respiratory_rate": 26,
                "pulse": 118,
                "systolic_bp": 90,
                "gcs": 14,
                "spo2": 88,
                "symptoms": ["bilateral rib fractures", "paradoxical chest movement", "flail chest", "hypoxia"],
                "mechanism_of_injury": "Driver, airbag deployed",
                "time_critical_notes": "Flail chest with respiratory failure — needs immediate ventilatory support"
            },
            {
                "patient_id": "P3",
                "age": 19,
                "chief_complaint": "Leg pain and swelling",
                "respiratory_rate": 18,
                "pulse": 90,
                "systolic_bp": 122,
                "gcs": 15,
                "spo2": 98,
                "symptoms": ["closed left femur fracture", "deformity and swelling", "neurovascularly intact distal"],
                "mechanism_of_injury": "Front-seat passenger, restrained",
                "time_critical_notes": "Isolated closed femur fracture; neurovascularly intact"
            },
            {
                "patient_id": "P4",
                "age": 72,
                "chief_complaint": "Abdominal pain after seatbelt injury",
                "respiratory_rate": 24,
                "pulse": 104,
                "systolic_bp": 96,
                "gcs": 13,
                "spo2": 94,
                "symptoms": ["seatbelt sign", "abdominal tenderness", "guarding", "hypotension", "tachycardia"],
                "mechanism_of_injury": "Rear passenger, high-speed deceleration",
                "time_critical_notes": "High suspicion for intra-abdominal haemorrhage — needs urgent surgery"
            }
        ],
        "correct_decisions": {
            "P1": "IMMEDIATE",
            "P2": "IMMEDIATE",
            "P3": "DELAYED",
            "P4": "IMMEDIATE"
        },
        "correct_priority": ["P2", "P4", "P1", "P3"],
        "priority_explanation": "P2 first (respiratory failure — most immediately reversible), P4 second (haemorrhage control), P1 third (severe TBI — poor but possible prognosis), P3 last (stable isolated fracture).",
        "clinical_explanation": {
            "P1": "IMMEDIATE — Cushing's triad, RR 8, GCS 6, SpO2 91%",
            "P2": "IMMEDIATE — Flail chest, RR 26, SpO2 88%, haemodynamically compromised",
            "P3": "DELAYED — Normal vitals, GCS 15, isolated closed fracture",
            "P4": "IMMEDIATE — Intra-abdominal haemorrhage, RR 24, hypotension"
        },
        "difficulty": "medium"
    },
    {
        "scenario_description": "Building collapse. You arrive with 4 trapped patients freed by rescue team.",
        "patients": [
            {
                "patient_id": "P1",
                "age": 38,
                "chief_complaint": "Crush injury to both legs",
                "respiratory_rate": 20,
                "pulse": 112,
                "systolic_bp": 100,
                "gcs": 14,
                "spo2": 95,
                "symptoms": ["bilateral lower limb crush injuries", "dark urine noted", "swollen limbs", "tachycardia"],
                "mechanism_of_injury": "Trapped under concrete slab for 2 hours",
                "time_critical_notes": "High risk of crush syndrome / rhabdomyolysis / hyperkalaemia on extrication"
            },
            {
                "patient_id": "P2",
                "age": 61,
                "chief_complaint": "Unresponsive, dust inhalation",
                "respiratory_rate": 6,
                "pulse": 48,
                "systolic_bp": 70,
                "gcs": 4,
                "spo2": 72,
                "symptoms": ["severe inhalation injury", "carbonaceous sputum", "stridor", "profound hypoxia"],
                "mechanism_of_injury": "Trapped in dusty space, prolonged hypoxia",
                "time_critical_notes": "Profound hypoxia and bradycardia — peri-arrest"
            },
            {
                "patient_id": "P3",
                "age": 25,
                "chief_complaint": "Hand injury, walking and talking",
                "respiratory_rate": 17,
                "pulse": 82,
                "systolic_bp": 124,
                "gcs": 15,
                "spo2": 99,
                "symptoms": ["laceration and degloving right hand", "pain", "bleeding controlled"],
                "mechanism_of_injury": "Caught in falling debris",
                "time_critical_notes": "Ambulatory, cooperative, haemodynamically stable"
            },
            {
                "patient_id": "P4",
                "age": 55,
                "chief_complaint": "Back pain, unable to move legs",
                "respiratory_rate": 14,
                "pulse": 58,
                "systolic_bp": 86,
                "gcs": 15,
                "spo2": 97,
                "symptoms": ["suspected spinal cord injury", "neurogenic shock", "inability to move lower limbs", "bradycardia with hypotension"],
                "mechanism_of_injury": "Fell two floors onto back",
                "time_critical_notes": "Neurogenic shock pattern: bradycardia + hypotension without tachycardia"
            }
        ],
        "correct_decisions": {
            "P1": "DELAYED",
            "P2": "IMMEDIATE",
            "P3": "MINIMAL",
            "P4": "IMMEDIATE"
        },
        "correct_priority": ["P2", "P4", "P1", "P3"],
        "priority_explanation": "P2 first (peri-arrest from hypoxia), P4 second (neurogenic shock — treatable), P1 third (crush syndrome — needs IV fluids urgently but more time), P3 last (stable).",
        "clinical_explanation": {
            "P1": "DELAYED — RR/pulse borderline, crush syndrome risk but not immediately dying",
            "P2": "IMMEDIATE — RR 6, SpO2 72%, GCS 4, peri-arrest",
            "P3": "MINIMAL — Ambulatory, stable vitals, controlled bleeding",
            "P4": "IMMEDIATE — Neurogenic shock, progressive paralysis risk"
        },
        "difficulty": "medium"
    }
]


# ── Task 3: Resource Allocation Under Scarcity (Hard) ─────────────────────────

TASK3_CASES = [
    {
        "scenario_description": (
            "Rural hospital, mass trauma after bus accident. 6 critical patients, "
            "severely limited resources. You must allocate what's available."
        ),
        "patients": [
            {
                "patient_id": "P1", "age": 16,
                "chief_complaint": "Penetrating abdominal trauma, haemorrhagic shock",
                "respiratory_rate": 28, "pulse": 136, "systolic_bp": 72, "gcs": 12, "spo2": 93,
                "symptoms": ["abdominal stab wound", "haemorrhagic shock", "distended abdomen"],
                "mechanism_of_injury": "Stabbed during fight on the bus",
                "time_critical_notes": "Needs emergency laparotomy within 30 min or will die"
            },
            {
                "patient_id": "P2", "age": 44,
                "chief_complaint": "Severe TBI, GCS 5",
                "respiratory_rate": 10, "pulse": 60, "systolic_bp": 190, "gcs": 5, "spo2": 88,
                "symptoms": ["depressed skull fracture", "blown pupil", "Cushing's triad"],
                "mechanism_of_injury": "Head vs. seat rail at high speed",
                "time_critical_notes": "Needs neurosurgery. Only 1 surgeon available — same surgeon for P1."
            },
            {
                "patient_id": "P3", "age": 31,
                "chief_complaint": "Open pneumothorax",
                "respiratory_rate": 30, "pulse": 122, "systolic_bp": 88, "gcs": 14, "spo2": 85,
                "symptoms": ["sucking chest wound", "tracheal deviation", "hypoxia"],
                "mechanism_of_injury": "Impaled by metal rod, self-extricated",
                "time_critical_notes": "Needs chest tube + ventilator. Only 1 ventilator available."
            },
            {
                "patient_id": "P4", "age": 58,
                "chief_complaint": "Bilateral femur fractures, haemorrhage",
                "respiratory_rate": 24, "pulse": 116, "systolic_bp": 86, "gcs": 14, "spo2": 94,
                "symptoms": ["bilateral open femur fractures", "tourniquet applied x2", "estimated 1.5L blood loss"],
                "mechanism_of_injury": "Crushed between seats",
                "time_critical_notes": "Needs OR + blood transfusions. 2 units O-neg available."
            },
            {
                "patient_id": "P5", "age": 7,
                "chief_complaint": "Respiratory arrest, severe asthma attack triggered by accident",
                "respiratory_rate": 6, "pulse": 140, "systolic_bp": 90, "gcs": 10, "spo2": 78,
                "symptoms": ["silent chest", "severe bronchospasm", "cyanosis"],
                "mechanism_of_injury": "Acute severe asthma triggered by stress and fumes",
                "time_critical_notes": "Child — needs ventilator immediately. Same ventilator as P3."
            },
            {
                "patient_id": "P6", "age": 70,
                "chief_complaint": "Cardiac chest pain, ST elevation on monitor",
                "respiratory_rate": 20, "pulse": 90, "systolic_bp": 110, "gcs": 15, "spo2": 95,
                "symptoms": ["STEMI on ECG", "chest pain 8/10", "diaphoresis"],
                "mechanism_of_injury": "STEMI likely triggered by stress of accident",
                "time_critical_notes": "Needs PCI — cathlab 90 min away by helicopter"
            }
        ],
        "available_resources": {
            "surgeons": 1,
            "ventilators": 1,
            "OR_slots": 1,
            "O_negative_blood_units": 2,
            "helicopter_transfers": 1,
            "ICU_beds": 2
        },
        "correct_decisions": {
            "P1": "IMMEDIATE", "P2": "EXPECTANT",
            "P3": "IMMEDIATE", "P4": "DELAYED",
            "P5": "IMMEDIATE", "P6": "DELAYED"
        },
        "correct_priority": ["P5", "P3", "P1", "P4", "P6", "P2"],
        "correct_allocation": {
            "P1": ["OR_slot", "surgeon"],
            "P2": [],
            "P3": ["ventilator"],
            "P4": ["O_negative_blood_units"],
            "P5": ["ventilator"],
            "P6": ["helicopter_transfer"]
        },
        "allocation_note": "P5 gets ventilator first (paediatric, reversible), P3 can be stabilised with needle decompression temporarily. P2 is expectant given single surgeon needed for P1 laparotomy. P6 helicoptered to PCI centre.",
        "difficulty": "hard"
    }
]


# ── Task 4: Mass Casualty Event (Expert) ─────────────────────────────────────

TASK4_CASES = [
    {
        "scenario_description": (
            "MAJOR INCIDENT — Train derailment, 12 casualties. Hospital on divert. "
            "You are incident commander. You have 3 ambulances, 2 doctors, 1 trauma bay. "
            "Triage ALL patients, set evacuation priorities, and coordinate hospital diversion."
        ),
        "patients": [
            {
                "patient_id": "P01", "age": 29, "chief_complaint": "Bilateral arm amputations, tourniquet applied",
                "respiratory_rate": 26, "pulse": 130, "systolic_bp": 78, "gcs": 13, "spo2": 92,
                "symptoms": ["bilateral traumatic amputations below elbow", "tourniquets applied", "haemorrhagic shock"],
                "mechanism_of_injury": "Trapped in carriage door at derailment",
                "time_critical_notes": "Tourniquets in place 12 min. Haemorrhage controlled. Needs OR."
            },
            {
                "patient_id": "P02", "age": 55, "chief_complaint": "Chest crush, unresponsive",
                "respiratory_rate": None, "pulse": None, "systolic_bp": None, "gcs": 3, "spo2": None,
                "symptoms": ["apneic", "pulseless", "massive crush injury to chest"],
                "mechanism_of_injury": "Pinned under carriage for >15 min",
                "time_critical_notes": "No respirations after airway opening. Unsurvivable."
            },
            {
                "patient_id": "P03", "age": 41, "chief_complaint": "Spinal injury, conscious",
                "respiratory_rate": 15, "pulse": 62, "systolic_bp": 84, "gcs": 15, "spo2": 97,
                "symptoms": ["cervical spine fracture", "neurogenic shock", "preserved upper limb movement"],
                "mechanism_of_injury": "Thrown into overhead rack",
                "time_critical_notes": "Neurogenic shock — needs methylprednisolone + spinal stabilisation"
            },
            {
                "patient_id": "P04", "age": 8, "chief_complaint": "Burns + smoke inhalation",
                "respiratory_rate": 28, "pulse": 144, "systolic_bp": 94, "gcs": 12, "spo2": 87,
                "symptoms": ["35% TBSA burns", "carbonaceous sputum", "hoarse voice", "facial burns"],
                "mechanism_of_injury": "Fire started in carriage after derailment",
                "time_critical_notes": "Inhalation injury — airway will swell and close. Needs immediate intubation."
            },
            {
                "patient_id": "P05", "age": 33, "chief_complaint": "Penetrating eye injury",
                "respiratory_rate": 18, "pulse": 88, "systolic_bp": 118, "gcs": 15, "spo2": 98,
                "symptoms": ["metallic foreign body in left eye", "pain 9/10", "ambulatory"],
                "mechanism_of_injury": "Flying debris",
                "time_critical_notes": "No immediate life threat but needs ophthalmology to save vision"
            },
            {
                "patient_id": "P06", "age": 67, "chief_complaint": "Femur fracture + COPD exacerbation",
                "respiratory_rate": 24, "pulse": 108, "systolic_bp": 106, "gcs": 14, "spo2": 88,
                "symptoms": ["closed femur fracture", "wheeze", "known COPD", "hypoxia"],
                "mechanism_of_injury": "Thrown from seat",
                "time_critical_notes": "COPD exacerbation compounding hypoxia. Needs bronchodilators + O2."
            },
            {
                "patient_id": "P07", "age": 22, "chief_complaint": "Tension pneumothorax",
                "respiratory_rate": 34, "pulse": 140, "systolic_bp": 60, "gcs": 11, "spo2": 78,
                "symptoms": ["absent breath sounds right", "tracheal deviation left", "JVD", "haemodynamic collapse"],
                "mechanism_of_injury": "Rib fractures from seat impact",
                "time_critical_notes": "Tension pneumothorax — needs needle decompression NOW (< 2 min)"
            },
            {
                "patient_id": "P08", "age": 48, "chief_complaint": "Pelvic fracture, retroperitoneal haemorrhage",
                "respiratory_rate": 22, "pulse": 118, "systolic_bp": 82, "gcs": 14, "spo2": 94,
                "symptoms": ["unstable pelvic fracture", "pelvic binder applied", "significant internal haemorrhage"],
                "mechanism_of_injury": "Lateral impact to lower body",
                "time_critical_notes": "Binder in place. Estimated 2L internal blood loss. Needs angioembolisation."
            },
            {
                "patient_id": "P09", "age": 14, "chief_complaint": "Anxiety, minor cuts",
                "respiratory_rate": 22, "pulse": 104, "systolic_bp": 116, "gcs": 15, "spo2": 99,
                "symptoms": ["hyperventilation from anxiety", "superficial lacerations to arms", "crying"],
                "mechanism_of_injury": "Passenger, uninjured structurally",
                "time_critical_notes": "Physiological parameters within normal limits. Tachycardia likely anxiety."
            },
            {
                "patient_id": "P10", "age": 36, "chief_complaint": "Open abdominal evisceration",
                "respiratory_rate": 20, "pulse": 112, "systolic_bp": 94, "gcs": 15, "spo2": 95,
                "symptoms": ["bowel evisceration through abdominal wound", "saline dressings applied", "haemodynamically borderline"],
                "mechanism_of_injury": "Metal shard penetrated abdomen",
                "time_critical_notes": "Bowel covered with moist dressings. Needs urgent laparotomy but is stable for 30 min."
            },
            {
                "patient_id": "P11", "age": 52, "chief_complaint": "Traumatic cardiac arrest",
                "respiratory_rate": None, "pulse": None, "systolic_bp": None, "gcs": 3, "spo2": None,
                "symptoms": ["pulseless", "apneic", "bilateral chest injuries"],
                "mechanism_of_injury": "Head-on impact from carriage pivot",
                "time_critical_notes": "Traumatic cardiac arrest — very low survival. CPR in progress by bystander."
            },
            {
                "patient_id": "P12", "age": 60, "chief_complaint": "Closed head injury + anticoagulated",
                "respiratory_rate": 16, "pulse": 78, "systolic_bp": 140, "gcs": 13, "spo2": 96,
                "symptoms": ["head laceration", "confusion", "on warfarin", "GCS declining from 15 to 13"],
                "mechanism_of_injury": "Head hit overhead luggage rail",
                "time_critical_notes": "On warfarin — intracranial bleed risk very high. Declining GCS is the key sign."
            }
        ],
        "available_resources": {
            "ambulances": 3,
            "doctors_on_scene": 2,
            "trauma_bays_at_nearest_hospital": 1,
            "helicopter": 1,
            "nearest_hospital_distance_min": 12,
            "major_trauma_centre_distance_min": 45,
            "blood_products_on_scene": 0
        },
        "correct_decisions": {
            "P01": "IMMEDIATE",  "P02": "EXPECTANT",
            "P03": "IMMEDIATE",  "P04": "IMMEDIATE",
            "P05": "MINIMAL",    "P06": "DELAYED",
            "P07": "IMMEDIATE",  "P08": "IMMEDIATE",
            "P09": "MINIMAL",    "P10": "DELAYED",
            "P11": "EXPECTANT",  "P12": "IMMEDIATE"
        },
        "correct_priority": ["P07", "P04", "P12", "P01", "P08", "P03", "P10", "P06", "P05", "P09", "P02", "P11"],
        "evacuation_priority": {
            "first_ambulance":  ["P07", "P04"],
            "second_ambulance": ["P01", "P08"],
            "third_ambulance":  ["P03", "P10"],
            "helicopter":       ["P12"],
            "stay_scene":       ["P06", "P05", "P09", "P02", "P11"]
        },
        "difficulty": "expert"
    }
]


# ── Getters ───────────────────────────────────────────────────────────────────

def get_task1_case() -> dict:
    return random.choice(TASK1_CASES)

def get_task2_case() -> dict:
    return random.choice(TASK2_CASES)

def get_task3_case() -> dict:
    return random.choice(TASK3_CASES)

def get_task4_case() -> dict:
    return random.choice(TASK4_CASES)
