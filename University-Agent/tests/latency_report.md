# Jarvis response-time benchmark

86 questions (spoken with Piper, recognised by Whisper). Times run from the end of the recording (the page's 0.7 s silence wait is not included).

- **First voice under 2 s: 80 / 86** (the answer itself, or "One moment." when the answer needs the LLM and is not ready after 0.7 s)
- Real answer audio under 2 s: 70 / 86
- Median first voice 0.90 s, median answer audio 0.90 s, worst answer audio 5.08 s
- Median parts: speech-to-text 0.49 s · RAG/answer 0.25 s · first text-to-speech piece 0.01 s

| # | category | lang | first voice s | answer audio s | STT | answer | TTS | mode | question | heard |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | prepared_en | en | **0.83** | 0.83 | 0.53 | 0.29 | 0.02 | msa_prepared_answer | How late can I arrive to my midterm exam? | How late can I arrive to my midterm exam? |
| 2 | prepared_en | en | **0.63** | 0.63 | 0.45 | 0.17 | 0.01 | msa_prepared_answer | Can I enter the final exam if I am late? | Can I enter the final exam if I am late? |
| 3 | prepared_en | en | **0.74** | 0.74 | 0.44 | 0.29 | 0.01 | msa_prepared_answer | What is the attendance rule at MSA? | What is the attendance rule at MSA? |
| 4 | prepared_en | en | **0.70** | 0.70 | 0.43 | 0.26 | 0.01 | msa_prepared_answer | How many lectures can I miss? | How many lectures can I miss? |
| 5 | prepared_en | en | **0.72** | 0.72 | 0.40 | 0.32 | 0.00 | msa_prepared_answer | What are the plagiarism rules? | What are the plagiarism rules? |
| 6 | prepared_en | en | **0.89** | 0.89 | 0.70 | 0.18 | 0.01 | msa_prepared_answer | What happens if I cheat in an exam? | What happens if I cheat in an exam? |
| 7 | prepared_en | en | **0.75** | 0.75 | 0.45 | 0.28 | 0.02 | msa_prepared_answer | What GPA do I need to graduate? | What GPA do I need to graduate? |
| 8 | prepared_en | en | **0.74** | 0.74 | 0.50 | 0.23 | 0.01 | msa_prepared_answer | What is academic probation? | What is academic probation? |
| 9 | prepared_en | en | **0.81** | 0.81 | 0.48 | 0.32 | 0.01 | msa_prepared_answer | How many credit hours do I need to graduate? | How many credit hours do I need to graduate? |
| 10 | prepared_en | en | **0.78** | 0.78 | 0.51 | 0.27 | 0.01 | msa_prepared_answer | How many credit hours can I take in summer? | How many credit hours can I take in summer? |
| 11 | prepared_en | en | **1.16** | 2.01 | 0.45 | 1.56 | 0.01 | rag_not_in_records | What is the ELPT? | What is the "elped"? |
| 12 | prepared_en | en | **0.80** | 0.80 | 0.50 | 0.30 | 0.01 | msa_prepared_answer | Do I need to take an English test? | Do I need to take an English test? |
| 13 | prepared_en | en | **0.85** | 0.85 | 0.54 | 0.29 | 0.02 | msa_prepared_answer | How do I register my courses? | How do I register my courses? |
| 14 | prepared_en | en | **0.69** | 0.69 | 0.50 | 0.19 | 0.01 | msa_prepared_answer | What do I need before course registration? | What do I need before course registration? |
| 15 | prepared_en | en | **1.01** | 1.01 | 0.54 | 0.47 | 0.01 | rag_not_in_records | What are the IGCSE requirements? | What are the eggs requirements? |
| 16 | prepared_en | en | **0.96** | 0.96 | 0.71 | 0.25 | 0.01 | msa_prepared_answer | What do American Diploma students need? | What do American diploma students need? |
| 17 | prepared_en | en | **0.70** | 0.70 | 0.50 | 0.20 | 0.01 | msa_prepared_answer | Where do I submit my admission papers? | Where do I submit my admission papers? |
| 18 | prepared_en | en | **0.65** | 0.65 | 0.44 | 0.20 | 0.01 | msa_prepared_answer | Where is the admission office? | Where is the admission office? |
| 19 | prepared_en | en | **0.76** | 0.76 | 0.45 | 0.31 | 0.01 | msa_prepared_answer | What documents do I need to apply? | What documents do I need to apply? |
| 20 | prepared_en | en | **0.66** | 0.66 | 0.48 | 0.17 | 0.01 | msa_prepared_answer | How do I apply to MSA? | How do I apply to MSA? |
| 21 | prepared_en | en | **0.68** | 0.68 | 0.42 | 0.25 | 0.00 | msa_prepared_answer | What is the minimum score for engineering? | What is the minimum score for engineering? |
| 22 | prepared_en | en | **1.13** | 1.54 | 0.43 | 0.92 | 0.19 | chromadb_rag+ollama:qwen2.5:1.5b-instruct-q4_K_M | What percentage do I need for dentistry? | What percentage do I need for dentistry? |
| 23 | prepared_en | en | **0.74** | 0.74 | 0.49 | 0.24 | 0.01 | msa_prepared_answer | Which faculties are with the University of Greenwich? | Which faculties are with the University of Greenwich? |
| 24 | prepared_en | en | **0.65** | 0.65 | 0.46 | 0.18 | 0.01 | msa_faculty_guide | Which faculties are with the University of Bedfordshire? | which faculties are with the University of Betrature. |
| 25 | prepared_en | en | **0.73** | 0.73 | 0.44 | 0.29 | 0.01 | msa_prepared_answer | How does the British dual degree work? | How does the British dual degree work? |
| 26 | prepared_en | en | **0.76** | 0.76 | 0.47 | 0.17 | 0.12 | msa_prepared_answer | Is the MSA degree accredited? | Is the MSA degree accredited? |
| 27 | prepared_en | en | **0.95** | 0.95 | 0.66 | 0.28 | 0.01 | msa_prepared_answer | Can MSA graduates join the engineers syndicate? | Can MSA graduates join the engineers' syndicate? |
| 28 | prepared_en | en | **0.76** | 0.76 | 0.45 | 0.31 | 0.01 | msa_prepared_answer | What scholarships does MSA offer? | What scholarships does MSA offer? |
| 29 | prepared_en | en | **0.67** | 0.67 | 0.47 | 0.19 | 0.01 | msa_prepared_answer | What scholarships are available? | What scholarships are available? |
| 30 | prepared_en | en | **0.77** | 0.77 | 0.46 | 0.30 | 0.01 | msa_prepared_answer | How do I pay the tuition fees? | How do I pay the tuition fees? |
| 31 | prepared_en | en | **0.68** | 0.68 | 0.47 | 0.19 | 0.02 | msa_prepared_answer | Do the fees increase every year? | Do the fees increase every year? |
| 32 | prepared_en | en | **0.76** | 0.76 | 0.47 | 0.28 | 0.01 | msa_prepared_answer | Can I join the UK summer abroad programme? | Can I join the UK Summer Abroad Program? |
| 33 | prepared_en | en | **1.18** | 2.54 | 0.47 | 1.63 | 0.43 | chromadb_rag+ollama:qwen2.5:1.5b-instruct-q4_K_M | Can I study in the UK during the summer? | Can I study in the UK during the summer? |
| 34 | prepared_en | en | **0.81** | 0.81 | 0.52 | 0.28 | 0.01 | msa_prepared_answer | Can I transfer to MSA from another university? | Can I transfer to MSA from another university? |
| 35 | prepared_en | en | **0.92** | 0.92 | 0.63 | 0.28 | 0.01 | msa_prepared_answer | What is the MSA hotline? | What is the MSA hotline? |
| 36 | prepared_en | en | **0.90** | 0.90 | 0.62 | 0.27 | 0.01 | msa_prepared_answer | How can I contact the university? | How can I contact the university? |
| 37 | prepared_en | en | **0.84** | 0.84 | 0.50 | 0.33 | 0.01 | msa_prepared_answer | How much is the bus to Maadi? | How much is the bus to Mari? |
| 38 | prepared_en | en | **0.97** | 0.97 | 0.75 | 0.20 | 0.01 | msa_prepared_answer | How do I subscribe to the university bus? | How do I subscribe to the University Bus? |
| 39 | prepared_en | en | **0.98** | 0.98 | 0.48 | 0.18 | 0.32 | msa_room_locator | What restaurants are in the food court? | What restaurants are in the food court? |
| 40 | prepared_en | en | **0.66** | 0.66 | 0.45 | 0.20 | 0.01 | msa_room_locator | Where can I eat on campus? | Where can I eat on campus? |
| 41 | prepared_en | en | **0.78** | 0.78 | 0.48 | 0.30 | 0.01 | msa_prepared_answer | What buildings are on the MSA campus? | What buildings are on the MSA campus? |
| 42 | prepared_en | en | **1.13** | 1.13 | 0.57 | 0.55 | 0.01 | msa_prepared_answer | Give me the campus buildings directory. | Give me the Campus Buildings directory. |
| 43 | prepared_en | en | **0.80** | 0.80 | 0.48 | 0.31 | 0.01 | msa_prepared_answer | What is MSA University? | What is MSA University? |
| 44 | prepared_en | en | **0.70** | 0.70 | 0.48 | 0.21 | 0.01 | msa_prepared_answer | What is MSA? | What is MSA? |
| 45 | room | en | **1.02** | 1.02 | 0.46 | 0.20 | 0.35 | msa_room_locator | Where is room C111? | Where is room C111? |
| 46 | room | en | **0.91** | 0.91 | 0.40 | 0.17 | 0.34 | msa_room_locator | Room C - 120. | Room C120. |
| 47 | room | en | **1.14** | 2.33 | 0.44 | 1.58 | 0.32 | chromadb_rag+ollama:qwen2.5:1.5b-instruct-q4_K_M | Where is room B201? | Where is room B-2001? |
| 48 | room | en | **0.94** | 0.94 | 0.44 | 0.16 | 0.34 | msa_room_locator | E225 | e225. |
| 49 | room | ar | **2.17** ⚠ | 2.17 | 1.53 | 0.25 | 0.40 | msa_room_locator | فين قاعة سي مية وحداشر؟ | فين قاعة C111 |
| 50 | room | ar | **1.61** | 1.61 | 1.39 | 0.22 | 0.01 | rag_not_in_records | فين قاعة B205؟ | فين قاعت بمئتان وحمسة |
| 51 | room | ar | **1.92** | 3.31 | 1.21 | 2.09 | 0.00 | rag_not_in_records | قاعة دي ميه واربعه | قاعت دي مه وربا |
| 52 | wing | en | **0.58** | 0.58 | 0.39 | 0.18 | 0.01 | msa_room_locator | Where is wing D? | Where is Wing D? |
| 53 | wing | ar | **2.25** ⚠ | 3.25 | 1.54 | 1.70 | 0.01 | rag_not_in_records | فين جناح A؟ | في نجنحني |
| 54 | ssb | en | **0.67** | 0.67 | 0.43 | 0.23 | 0.01 | msa_room_locator | Where is Student Affairs? | Where a student affairs? |
| 55 | ssb | ar | **1.95** | 5.08 | 1.24 | 3.36 | 0.48 | chromadb_rag+ollama:qwen2.5:1.5b-instruct-q4_K_M | فين شؤون الطلاب؟ | فين شؤون اقتلد |
| 56 | ssb | en | **0.73** | 0.73 | 0.53 | 0.19 | 0.01 | msa_room_locator | Where is the SSB? | Where is the SSB? |
| 57 | location | en | **0.67** | 0.67 | 0.47 | 0.20 | 0.01 | msa_room_locator | Where is MSA on Google Maps? | Where is MSA on Google Maps? |
| 58 | location | en | **0.68** | 0.68 | 0.47 | 0.21 | 0.01 | msa_room_locator | Where is the library? | Where is the library? |
| 59 | location | en | **0.63** | 0.63 | 0.44 | 0.18 | 0.01 | msa_room_locator | Where is the bus room? | Where is the bus room? |
| 60 | faculties | en | **0.67** | 0.67 | 0.47 | 0.19 | 0.01 | msa_faculty_guide | What are the faculties MSA University has? | What are the faculties MSA University has? |
| 61 | faculties | ar | **1.35** | 1.35 | 1.17 | 0.18 | 0.01 | msa_faculty_guide | ايه هي كليات الجامعة؟ | تيه هي كليات الجامعة |
| 62 | tuition | en | **0.91** | 0.91 | 0.73 | 0.17 | 0.02 | msa_tuition_guide | What are the tuition fees for each faculty? | What are the tuition fees for each faculty? |
| 63 | tuition | en | **1.38** | 1.38 | 0.42 | 0.18 | 0.77 | msa_tuition_guide | How much is engineering per year? | How much is engineering per year? |
| 64 | tuition | ar | **2.48** ⚠ | 2.48 | 1.60 | 0.26 | 0.62 | msa_tuition_guide | مصاريف كلية الهندسة كام؟ | مصاريف كلية الهندسة كام |
| 65 | tuition | en | **1.40** | 1.40 | 0.49 | 0.17 | 0.73 | msa_tuition_guide | How much are dentistry fees? | How much are dentistry fees? |
| 66 | faculty_faq | en | **1.08** | 1.08 | 0.50 | 0.16 | 0.42 | msa_faculty_guide | What does the Faculty of Computer Science teach? | What does the faculty of computer science teach? |
| 67 | faculty_faq | en | **1.02** | 1.02 | 0.48 | 0.18 | 0.36 | msa_faculty_guide | Tell me about the Faculty of Pharmacy. | Tell me about the Faculty of Pharmacy. |
| 68 | prepared_ar | ar | **2.06** ⚠ | 2.06 | 1.87 | 0.17 | 0.01 | msa_prepared_answer | لو اتأخرت على الامتحان أقدر أدخل؟ | لو التأخرت على الامتحاني أقدر أدخلها |
| 69 | prepared_ar | ar | **1.93** | 1.93 | 1.66 | 0.26 | 0.01 | msa_prepared_answer | نسبة الحضور كام؟ | نسبة الحضورك |
| 70 | prepared_ar | ar | **2.68** ⚠ | 5.04 | 1.98 | 3.05 | 0.01 | rag_not_in_records | ايه الاوراق المطلوبة للتقديم؟ | أيها لو راق المقلوبة للتقديم |
| 71 | prepared_ar | ar | **1.55** | 1.55 | 1.31 | 0.23 | 0.01 | msa_prepared_answer | فين مكتب القبول؟ | فين مكتب القبولي |
| 72 | prepared_ar | ar | **1.57** | 1.57 | 1.33 | 0.24 | 0.01 | rag_not_in_records | اشتراك الاتوبيس بكام؟ | اشتراكوا لتوبيس بك |
| 73 | prepared_ar | ar | **1.76** | 1.76 | 1.43 | 0.31 | 0.01 | msa_prepared_answer | ايه هو الانذار الاكاديمي؟ | أيه هو اليانذار الأكاديميه |
| 74 | prepared_ar | ar | **1.93** | 1.93 | 1.73 | 0.19 | 0.02 | msa_prepared_answer | الحد الادنى لكلية الصيدلة كام؟ | الحد الأدنى لكلية الصيدلة كام |
| 75 | prepared_ar | ar | **1.63** | 1.63 | 1.43 | 0.19 | 0.01 | msa_room_locator | ايه المطاعم اللي في الفود كورت؟ | أيه المطاعم اللي في الفودي كورت؟ |
| 76 | prepared_ar | ar | **1.92** | 4.59 | 1.22 | 3.17 | 0.21 | chromadb_rag+ollama:qwen2.5:1.5b-instruct-q4_K_M | رقم الجامعة ايه؟ | هقم الجامعة إيه؟ |
| 77 | prepared_ar | ar | **1.45** | 1.45 | 1.27 | 0.16 | 0.02 | msa_prepared_answer | فيه منح في الجامعة؟ | فيه منح في الجامعة |
| 78 | llm | en | **1.46** | 2.94 | 0.75 | 1.70 | 0.50 | chromadb_rag+ollama:qwen2.5:1.5b-instruct-q4_K_M | What is the architectural design and campus layout of MSA University? | What is the architectural design and campus layout of MSA University? |
| 79 | llm | en | **1.22** | 2.66 | 0.51 | 1.86 | 0.29 | chromadb_rag+ollama:qwen2.5:1.5b-instruct-q4_K_M | Does MSA have a gym? | Doesn't this see have a gym? |
| 80 | llm | en | **1.37** | 1.37 | 0.46 | 0.55 | 0.37 | chromadb_rag+ollama:qwen2.5:1.5b-instruct-q4_K_M | What clubs and student activities are there? | What clubs and student activities are there? |
| 81 | llm | en | **1.17** | 2.14 | 0.45 | 1.68 | 0.01 | rag_not_in_records | What is the Opera House used for? | What is the opera house used for? |
| 82 | llm | en | **1.20** | 2.55 | 0.49 | 1.71 | 0.35 | chromadb_rag+ollama:qwen2.5:1.5b-instruct-q4_K_M | Can I study abroad for a semester? | Can I study abroad for a semester? |
| 83 | llm | ar | **2.35** ⚠ | 3.90 | 1.64 | 2.25 | 0.01 | rag_not_in_records | ايه الانشطة الطلابية في الجامعة؟ | إهلا شطة الطلابية في الجامعة؟ |
| 84 | llm | ar | **1.90** | 1.90 | 1.27 | 0.62 | 0.01 | chromadb_rag+ollama:qwen2.5:1.5b-instruct-q4_K_M | هل في سكن للطلاب؟ | هل في سكن لتلابي؟ |
| 85 | unknown | en | **0.78** | 0.78 | 0.42 | 0.36 | 0.01 | rag_not_in_records | What is the WiFi password? | What is the wifi password? |
| 86 | unknown | en | **0.61** | 0.61 | 0.43 | 0.18 | 0.01 | rag_not_in_records | Who won the football match yesterday? | Who won the football match yesterday? |
