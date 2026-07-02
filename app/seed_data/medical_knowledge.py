"""Medical knowledge base for seeding the RAG system (M6)."""

MEDICAL_DOCUMENTS = [
    {
        "title": "Common Cold vs Flu: Symptoms and Treatment",
        "source": "CDC Guidelines",
        "text": """The common cold and influenza (flu) are both respiratory illnesses but caused by different viruses. 
Cold symptoms are usually milder than flu. Common cold symptoms include: runny or stuffy nose, sore throat, cough, 
congestion, slight body aches, sneezing, and low-grade fever. Flu symptoms include: fever over 100.4°F (38°C), 
aching muscles, chills and sweats, headache, dry persistent cough, fatigue and weakness, and nasal congestion.
Treatment for colds includes rest, hydration, over-the-counter pain relievers, and humidifiers. 
Flu treatment includes antiviral drugs (prescribed by a doctor), rest, hydration, and fever reducers.
Prevention includes annual flu vaccination, hand washing, and avoiding close contact with sick individuals.
Most colds resolve in 7-10 days. Flu typically resolves in 1-2 weeks but complications can occur.""",
        "metadata": {"category": "infectious_diseases", "severity": "common"}
    },
    {
        "title": "Headache Types and Management",
        "source": "Mayo Clinic",
        "text": """Headaches are one of the most common health complaints. There are several types: 
Tension headaches are the most common, causing mild to moderate pain that feels like a tight band around the head. 
Migraines cause intense throbbing pain, often on one side, accompanied by nausea, vomiting, and sensitivity to light and sound. 
Cluster headaches cause severe burning or piercing pain around one eye, occurring in cyclical patterns. 
Sinus headaches cause deep constant pain in the cheekbones, forehead, or bridge of the nose.
Common triggers include stress, lack of sleep, dehydration, certain foods, hormonal changes, and environmental factors.
Treatment varies by type: over-the-counter pain relievers for tension headaches, prescription medications for migraines, 
and oxygen therapy for cluster headaches. Lifestyle changes, stress management, and regular sleep patterns can help prevent headaches.
Seek immediate medical attention for sudden severe headache, headache with fever or stiff neck, or headache after head injury.""",
        "metadata": {"category": "neurology", "severity": "common"}
    },
    {
        "title": "Fever: Causes and When to Seek Help",
        "source": "WHO Health Guidelines",
        "text": """Fever is a temporary increase in body temperature, often due to an illness. A fever is generally 
considered to be 100.4°F (38°C) or higher. Fever is the body's natural response to fighting infections.
Common causes include viral infections (cold, flu, COVID-19), bacterial infections (strep throat, urinary tract infections), 
inflammatory conditions, heat exhaustion, and certain medications.
For adults, seek medical attention if fever reaches 103°F (39.4°C) or higher, lasts more than three days, 
or is accompanied by severe headache, rash, difficulty breathing, chest pain, confusion, or persistent vomiting.
For children, consult a doctor for fever over 102°F (38.9°C), fever lasting more than three days, 
or if the child is unusually irritable, lethargic, or has a rash.
Home management includes rest, hydration, over-the-counter fever reducers (acetaminophen or ibuprofen), 
and light clothing. Do not give aspirin to children due to Reye's syndrome risk.""",
        "metadata": {"category": "general_medicine", "severity": "common"}
    },
    {
        "title": "Understanding Blood Pressure",
        "source": "American Heart Association",
        "text": """Blood pressure is the force of blood pushing against artery walls. It's measured as two numbers: 
systolic (pressure during heartbeats) over diastolic (pressure between beats). Normal blood pressure is below 120/80 mmHg.
Elevated blood pressure (120-129 systolic, less than 80 diastolic) increases risk of developing hypertension.
Hypertension Stage 1 (130-139 systolic or 80-89 diastolic) may require lifestyle changes and possibly medication.
Hypertension Stage 2 (140 or higher systolic or 90 or higher diastolic) typically requires medication.
Hypertensive crisis (180/120 or higher) requires immediate medical attention.
Risk factors include age, family history, obesity, sedentary lifestyle, smoking, high sodium intake, stress, and certain chronic conditions.
Management includes reducing sodium intake, regular exercise, maintaining healthy weight, limiting alcohol, 
quitting smoking, stress reduction, and taking prescribed medications consistently.
Uncontrolled hypertension can lead to heart attack, stroke, kidney damage, and vision loss.""",
        "metadata": {"category": "cardiovascular", "severity": "serious"}
    },
    {
        "title": "Diabetes Type 2: Overview and Management",
        "source": "Diabetes UK",
        "text": """Type 2 diabetes is a chronic condition affecting how the body processes blood sugar (glucose). 
Unlike type 1 diabetes, the body still produces insulin but becomes resistant to it or doesn't produce enough.
Risk factors include being overweight, age 45+, family history, physical inactivity, and certain ethnic backgrounds.
Symptoms include increased thirst, frequent urination, increased hunger, unintended weight loss, fatigue, 
blurred vision, slow-healing sores, and frequent infections. Many people have no symptoms initially.
Diagnosis is through blood tests: A1C test (6.5% or higher), fasting plasma glucose (126 mg/dL or higher), 
or oral glucose tolerance test (200 mg/dL or higher after 2 hours).
Management includes healthy eating (controlling carbohydrates, increasing fiber), regular physical activity, 
monitoring blood sugar, oral medications (metformin is often first-line), and possibly insulin.
Complications of poorly managed diabetes include heart disease, kidney disease, nerve damage, eye damage, 
and foot problems. Regular check-ups and good blood sugar control significantly reduce complication risks.""",
        "metadata": {"category": "endocrinology", "severity": "chronic"}
    },
    {
        "title": "Allergies: Types, Symptoms, and Treatment",
        "source": "Asthma and Allergy Foundation",
        "text": """Allergies occur when the immune system reacts to a foreign substance (allergen) that is typically harmless. 
Common allergens include pollen, dust mites, mold, pet dander, certain foods (peanuts, tree nuts, shellfish, eggs, milk), 
insect stings, and medications.
Symptoms vary by type: seasonal allergies (hay fever) cause sneezing, runny nose, itchy eyes, and congestion. 
Food allergies can cause hives, swelling, digestive issues, and in severe cases, anaphylaxis. 
Skin allergies (contact dermatitis) cause rashes, itching, and redness.
Treatment includes antihistamines (over-the-counter or prescription), nasal sprays, eye drops, 
allergy shots (immunotherapy), and avoiding known triggers.
For severe allergies, carrying an epinephrine auto-injector (EpiPen) is essential. 
Anaphylaxis is a medical emergency requiring immediate epinephrine and emergency care.
Allergy testing (skin prick or blood test) can identify specific triggers.""",
        "metadata": {"category": "immunology", "severity": "variable"}
    },
    {
        "title": "Mental Health: Recognizing Depression",
        "source": "National Institute of Mental Health",
        "text": """Depression (major depressive disorder) is a common but serious mood disorder that affects how you feel, 
think, and handle daily activities. It's more than just feeling sad or going through a rough patch.
Symptoms lasting at least two weeks may include: persistent sad or empty mood, loss of interest in activities once enjoyed, 
significant weight changes, sleep disturbances (insomnia or oversleeping), fatigue, feelings of worthlessness or guilt, 
difficulty concentrating, and thoughts of death or suicide.
Risk factors include family history, major life changes, trauma, certain medical conditions, and substance use.
Treatment is highly effective and includes psychotherapy (talk therapy), antidepressant medications, 
or a combination of both. Lifestyle changes like regular exercise, adequate sleep, and social connection also help.
If you or someone you know is in crisis, call emergency services or a crisis hotline immediately. 
Depression is treatable, and seeking help is a sign of strength, not weakness.""",
        "metadata": {"category": "mental_health", "severity": "serious"}
    },
    {
        "title": "Aspirin: Uses, Benefits, and Risks",
        "source": "FDA Drug Information",
        "text": """Aspirin (acetylsalicylic acid) is one of the most widely used medications worldwide. 
It belongs to a class of drugs called salicylates and has three main actions: pain relief (analgesic), 
fever reduction (antipyretic), and anti-inflammatory effects. At low doses, it also prevents blood clotting (antiplatelet).
Common uses include: relief of mild to moderate pain (headache, toothache, menstrual cramps), 
reduction of fever, relief of inflammatory conditions (arthritis), and prevention of heart attack and stroke in high-risk patients.
Side effects include: stomach irritation, heartburn, nausea, and increased bleeding risk. 
Serious side effects include gastrointestinal bleeding, allergic reactions, and Reye's syndrome in children.
Warnings: Do not give to children or teenagers with viral illnesses due to Reye's syndrome risk. 
Avoid if you have bleeding disorders, stomach ulcers, or aspirin allergy. 
Consult a doctor before daily aspirin therapy for heart health. 
Interactions include blood thinners (warfarin), other NSAIDs, and certain blood pressure medications.""",
        "metadata": {"category": "pharmacology", "severity": "common"}
    },
    {
        "title": "Emergency First Aid: Basic Life Support",
        "source": "Red Cross First Aid Guide",
        "text": """Basic life support (BLS) is a level of medical care used for victims of life-threatening illnesses or injuries 
until they can be given full medical care. Key components include CPR, controlling bleeding, and managing choking.
CPR (Cardiopulmonary Resuscitation): For adults, push hard and fast in the center of the chest at 100-120 compressions per minute, 
at least 2 inches deep. After 30 compressions, give 2 rescue breaths. Continue until emergency services arrive.
Choking: For conscious adults, perform the Heimlich maneuver (abdominal thrusts). Stand behind the person, 
place your fist above their navel, and thrust inward and upward. For infants, use back blows and chest thrusts.
Bleeding control: Apply direct pressure to the wound with a clean cloth. Elevate the injured area if possible. 
Apply a tourniquet only for severe, life-threatening bleeding on limbs.
Burns: Cool the burn under cool (not cold) running water for at least 10 minutes. Cover with sterile gauze. 
Do not apply ice, butter, or ointments. Seek medical attention for severe burns.
Always call emergency services first in any life-threatening situation. Time is critical.""",
        "metadata": {"category": "emergency", "severity": "emergency"}
    },
    {
        "title": "Nutrition Basics: Balanced Diet Guidelines",
        "source": "USDA Dietary Guidelines",
        "text": """A balanced diet provides the nutrients your body needs to function correctly. The key is eating a variety of foods 
from all food groups in appropriate amounts.
The five food groups are: fruits (2 cups per day for adults), vegetables (2.5-3 cups), grains (6-8 ounces, half whole grains), 
protein foods (5-6.5 ounces including lean meat, poultry, fish, eggs, beans, nuts), and dairy (3 cups or alternatives).
Key nutrients include: carbohydrates (45-65% of daily calories, preferably complex carbs), 
protein (10-35%, essential for tissue repair), fats (20-35%, focus on unsaturated fats), 
fiber (25-38 grams, aids digestion and heart health), vitamins and minerals (varied diet covers most needs).
Hydration: 8-10 cups of water daily, more with exercise or hot weather.
Limit added sugars (less than 10% of daily calories), saturated fats (less than 10%), and sodium (less than 2300mg).
A balanced diet reduces risk of heart disease, diabetes, certain cancers, and supports overall health.""",
        "metadata": {"category": "nutrition", "severity": "common"}
    },
]