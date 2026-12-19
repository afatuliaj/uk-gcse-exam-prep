"""UK exam-board metadata: subject -> year group -> exam board -> {topics, assessment_structure}.

Covers GCSE and A-Level Mathematics, Biology, Chemistry and Physics across AQA, Edexcel and OCR.
"""

REAL_SUBJECTS_DATA = {   'Mathematics': {   'GCSE': {   'AQA': {   'topics': [   'Number',
                                                            'Algebra',
                                                            'Geometry and Measures',
                                                            'Statistics',
                                                            'Probability',
                                                            'Ratio, Proportion and Rates of '
                                                            'Change'],
                                              'assessment_structure': {   'papers': 3,
                                                                          'duration_minutes': 90,
                                                                          'marks_per_paper': 80,
                                                                          'total_marks': 240,
                                                                          'calculator_policy': 'Paper '
                                                                                               '1: '
                                                                                               'No '
                                                                                               'calculator, '
                                                                                               'Papers '
                                                                                               '2&3: '
                                                                                               'Calculator '
                                                                                               'allowed'}},
                                   'Edexcel': {   'topics': [   'Number',
                                                                'Algebra',
                                                                'Geometry and Measures',
                                                                'Statistics',
                                                                'Probability',
                                                                'Ratio, Proportion and Rates of '
                                                                'Change'],
                                                  'assessment_structure': {   'papers': 3,
                                                                              'duration_minutes': 90,
                                                                              'marks_per_paper': 80,
                                                                              'total_marks': 240,
                                                                              'calculator_policy': 'Paper '
                                                                                                   '1: '
                                                                                                   'No '
                                                                                                   'calculator, '
                                                                                                   'Papers '
                                                                                                   '2&3: '
                                                                                                   'Calculator '
                                                                                                   'allowed'}},
                                   'OCR': {   'topics': [   'Number',
                                                            'Algebra',
                                                            'Geometry and Measures',
                                                            'Statistics',
                                                            'Probability',
                                                            'Ratio, Proportion and Rates of '
                                                            'Change'],
                                              'assessment_structure': {   'papers': 3,
                                                                          'duration_minutes': 90,
                                                                          'marks_per_paper': 100,
                                                                          'total_marks': 300,
                                                                          'calculator_policy': 'Papers '
                                                                                               '1&3: '
                                                                                               'Calculator '
                                                                                               'allowed, '
                                                                                               'Paper '
                                                                                               '2: '
                                                                                               'No '
                                                                                               'calculator'}}},
                       'A-Level': {   'AQA': {   'topics': [   'Algebra and Functions',
                                                               'Coordinate Geometry',
                                                               'Sequences and Series',
                                                               'Trigonometry',
                                                               'Exponentials and Logarithms',
                                                               'Differentiation',
                                                               'Integration',
                                                               'Vectors',
                                                               'Probability and Statistical '
                                                               'Distributions',
                                                               'Hypothesis Testing',
                                                               'Kinematics',
                                                               "Forces, Newton's Laws and Moments"],
                                                 'assessment_structure': {   'papers': 3,
                                                                             'duration_minutes': 120,
                                                                             'marks_per_paper': 100,
                                                                             'total_marks': 300,
                                                                             'calculator_policy': 'All '
                                                                                                  'papers: '
                                                                                                  'Calculator '
                                                                                                  'allowed'}},
                                      'Edexcel': {   'topics': [   'Algebra and Functions',
                                                                   'Coordinate Geometry',
                                                                   'Sequences and Series',
                                                                   'Trigonometry',
                                                                   'Exponentials and Logarithms',
                                                                   'Differentiation',
                                                                   'Integration',
                                                                   'Vectors',
                                                                   'Probability and Statistical '
                                                                   'Distributions',
                                                                   'Hypothesis Testing',
                                                                   'Kinematics',
                                                                   "Forces, Newton's Laws and "
                                                                   'Moments'],
                                                     'assessment_structure': {   'papers': 3,
                                                                                 'duration_minutes': 120,
                                                                                 'marks_per_paper': 100,
                                                                                 'total_marks': 300,
                                                                                 'calculator_policy': 'All '
                                                                                                      'papers: '
                                                                                                      'Calculator '
                                                                                                      'allowed'}},
                                      'OCR': {   'topics': [   'Algebra and Functions',
                                                               'Coordinate Geometry',
                                                               'Sequences and Series',
                                                               'Trigonometry',
                                                               'Exponentials and Logarithms',
                                                               'Differentiation',
                                                               'Integration',
                                                               'Vectors',
                                                               'Probability and Statistical '
                                                               'Distributions',
                                                               'Hypothesis Testing',
                                                               'Kinematics',
                                                               "Forces, Newton's Laws and Moments"],
                                                 'assessment_structure': {   'papers': 3,
                                                                             'duration_minutes': 120,
                                                                             'marks_per_paper': 100,
                                                                             'total_marks': 300,
                                                                             'calculator_policy': 'All '
                                                                                                  'papers: '
                                                                                                  'Calculator '
                                                                                                  'allowed'}}}},
    'Biology': {   'GCSE': {   'AQA': {   'topics': [   'Cell Biology',
                                                        'Organisation',
                                                        'Infection and Response',
                                                        'Bioenergetics',
                                                        'Homeostasis and Response',
                                                        'Inheritance, Variation and Evolution',
                                                        'Ecology'],
                                          'assessment_structure': {   'papers': 2,
                                                                      'duration_minutes': 105,
                                                                      'marks_per_paper': 100,
                                                                      'total_marks': 200,
                                                                      'calculator_policy': 'All '
                                                                                           'papers: '
                                                                                           'Calculator '
                                                                                           'allowed'}},
                               'Edexcel': {   'topics': [   'Key Concepts in Biology',
                                                            'Cells and Control',
                                                            'Genetics',
                                                            'Natural Selection and Genetic '
                                                            'Modification',
                                                            'Health, Disease, and Development of '
                                                            'Medicines',
                                                            'Plant Structures and Functions',
                                                            'Animal Coordination, Control, and '
                                                            'Homeostasis',
                                                            'Exchange and Transport in Animals',
                                                            'Ecosystems and Material Cycles'],
                                              'assessment_structure': {   'papers': 2,
                                                                          'duration_minutes': 110,
                                                                          'marks_per_paper': 100,
                                                                          'total_marks': 200,
                                                                          'calculator_policy': 'All '
                                                                                               'papers: '
                                                                                               'Calculator '
                                                                                               'allowed'}},
                               'OCR': {   'topics': [   'Cell Level Systems',
                                                        'Scaling Up',
                                                        'Organism Level Systems',
                                                        'Community Level Systems',
                                                        'Genes, Inheritance and Selection',
                                                        'Global Challenges'],
                                          'assessment_structure': {   'papers': 2,
                                                                      'duration_minutes': 105,
                                                                      'marks_per_paper': 100,
                                                                      'total_marks': 200,
                                                                      'calculator_policy': 'All '
                                                                                           'papers: '
                                                                                           'Calculator '
                                                                                           'allowed'}}},
                   'A-Level': {   'AQA': {   'topics': [   'Biological Molecules',
                                                           'Cells',
                                                           'Organisms Exchange Substances with '
                                                           'Environment',
                                                           'Genetic Information, Variation and '
                                                           'Relationships',
                                                           'Energy Transfers In and Between '
                                                           'Organisms',
                                                           'Organisms Respond to Changes',
                                                           'Genetics, Populations, Evolution and '
                                                           'Ecosystems',
                                                           'Gene Expression'],
                                             'assessment_structure': {   'papers': 3,
                                                                         'duration_minutes': 120,
                                                                         'marks_per_paper': 100,
                                                                         'total_marks': 300,
                                                                         'calculator_policy': 'All '
                                                                                              'papers: '
                                                                                              'Calculator '
                                                                                              'allowed'}},
                                  'Edexcel': {   'topics': [   'Lifestyle, Transport, Genes and '
                                                               'Health',
                                                               'Development, Plants and the '
                                                               'Environment',
                                                               'General and Practical Principles '
                                                               'in Biology',
                                                               'Energy, Exercise and Coordination',
                                                               'Natural Environment and Species '
                                                               'Survival'],
                                                 'assessment_structure': {   'papers': 3,
                                                                             'duration_minutes': 120,
                                                                             'marks_per_paper': 100,
                                                                             'total_marks': 300,
                                                                             'calculator_policy': 'All '
                                                                                                  'papers: '
                                                                                                  'Calculator '
                                                                                                  'allowed'}},
                                  'OCR': {   'topics': [   'Development of Practical Skills in '
                                                           'Biology',
                                                           'Foundations in Biology',
                                                           'Exchange and Transport',
                                                           'Biodiversity, Evolution and Disease',
                                                           'Communication, Homeostasis and Energy',
                                                           'Genetics, Evolution and Ecosystems'],
                                             'assessment_structure': {   'papers': 3,
                                                                         'duration_minutes': 135,
                                                                         'marks_per_paper': 100,
                                                                         'total_marks': 300,
                                                                         'calculator_policy': 'All '
                                                                                              'papers: '
                                                                                              'Calculator '
                                                                                              'allowed'}}}},
    'Physics': {   'GCSE': {   'AQA': {   'topics': [   'Forces',
                                                        'Energy',
                                                        'Waves',
                                                        'Electricity',
                                                        'Magnetism and Electromagnetism',
                                                        'Particle Model of Matter',
                                                        'Atomic Structure',
                                                        'Space Physics'],
                                          'assessment_structure': {   'papers': 2,
                                                                      'duration_minutes': 105,
                                                                      'marks_per_paper': 100,
                                                                      'total_marks': 200,
                                                                      'calculator_policy': 'All '
                                                                                           'papers: '
                                                                                           'Calculator '
                                                                                           'allowed'}},
                               'Edexcel': {   'topics': [   'Forces and Motion',
                                                            'Conservation of Energy',
                                                            'Waves',
                                                            'Light and the Electromagnetic '
                                                            'Spectrum',
                                                            'Radioactivity',
                                                            'Astronomy'],
                                              'assessment_structure': {   'papers': 2,
                                                                          'duration_minutes': 110,
                                                                          'marks_per_paper': 100,
                                                                          'total_marks': 200,
                                                                          'calculator_policy': 'All '
                                                                                               'papers: '
                                                                                               'Calculator '
                                                                                               'allowed'}},
                               'OCR': {   'topics': [   'Matter',
                                                        'Forces',
                                                        'Electricity',
                                                        'Magnetism',
                                                        'Waves',
                                                        'Energy',
                                                        'Global Challenges'],
                                          'assessment_structure': {   'papers': 2,
                                                                      'duration_minutes': 105,
                                                                      'marks_per_paper': 100,
                                                                      'total_marks': 200,
                                                                      'calculator_policy': 'All '
                                                                                           'papers: '
                                                                                           'Calculator '
                                                                                           'allowed'}}},
                   'A-Level': {   'AQA': {   'topics': [   'Measurements and Their Errors',
                                                           'Particles and Radiation',
                                                           'Waves',
                                                           'Mechanics and Materials',
                                                           'Electricity',
                                                           'Further Mechanics and Thermal Physics',
                                                           'Fields and Their Consequences',
                                                           'Nuclear Physics'],
                                             'assessment_structure': {   'papers': 3,
                                                                         'duration_minutes': 120,
                                                                         'marks_per_paper': 100,
                                                                         'total_marks': 300,
                                                                         'calculator_policy': 'All '
                                                                                              'papers: '
                                                                                              'Calculator '
                                                                                              'allowed'}},
                                  'Edexcel': {   'topics': [   'Working as a Physicist',
                                                               'Mechanics',
                                                               'Electric Circuits',
                                                               'Materials',
                                                               'Waves and the Particle Nature of '
                                                               'Light',
                                                               'Radioactivity and Nuclear Physics'],
                                                 'assessment_structure': {   'papers': 3,
                                                                             'duration_minutes': 120,
                                                                             'marks_per_paper': 100,
                                                                             'total_marks': 300,
                                                                             'calculator_policy': 'All '
                                                                                                  'papers: '
                                                                                                  'Calculator '
                                                                                                  'allowed'}},
                                  'OCR': {   'topics': [   'Development of Practical Skills in '
                                                           'Physics',
                                                           'Foundations of Physics',
                                                           'Forces and Motion',
                                                           'Electrons, Waves and Photons',
                                                           'Newtonian World and Astrophysics',
                                                           'Particles and Medical Physics'],
                                             'assessment_structure': {   'papers': 3,
                                                                         'duration_minutes': 135,
                                                                         'marks_per_paper': 100,
                                                                         'total_marks': 300,
                                                                         'calculator_policy': 'All '
                                                                                              'papers: '
                                                                                              'Calculator '
                                                                                              'allowed'}}}},
    'Chemistry': {   'GCSE': {   'AQA': {   'topics': [   'Atomic Structure and the Periodic Table',
                                                          'Bonding, Structure, and Properties of '
                                                          'Matter',
                                                          'Quantitative Chemistry',
                                                          'Chemical Changes',
                                                          'Energy Changes',
                                                          'Rate and Extent of Chemical Change',
                                                          'Organic Chemistry',
                                                          'Chemical Analysis',
                                                          'Chemistry of the Atmosphere',
                                                          'Using Resources'],
                                            'assessment_structure': {   'papers': 2,
                                                                        'duration_minutes': 105,
                                                                        'marks_per_paper': 100,
                                                                        'total_marks': 200,
                                                                        'calculator_policy': 'All '
                                                                                             'papers: '
                                                                                             'Calculator '
                                                                                             'allowed'}},
                                 'Edexcel': {   'topics': [   'Key Concepts in Chemistry',
                                                              'States of Matter',
                                                              'Methods of Separating and Purifying '
                                                              'Substances',
                                                              'Atomic Structure',
                                                              'Ionic Compounds',
                                                              'Covalent Compounds',
                                                              'Metallic Compounds',
                                                              'Chemical Reactions'],
                                                'assessment_structure': {   'papers': 2,
                                                                            'duration_minutes': 110,
                                                                            'marks_per_paper': 100,
                                                                            'total_marks': 200,
                                                                            'calculator_policy': 'All '
                                                                                                 'papers: '
                                                                                                 'Calculator '
                                                                                                 'allowed'}},
                                 'OCR': {   'topics': [   'Elements, Compounds and Mixtures',
                                                          'Chemical Patterns',
                                                          'Chemicals of the Natural Environment',
                                                          'Material Choices',
                                                          'Chemical Analysis',
                                                          'Making Useful Chemicals'],
                                            'assessment_structure': {   'papers': 2,
                                                                        'duration_minutes': 105,
                                                                        'marks_per_paper': 100,
                                                                        'total_marks': 200,
                                                                        'calculator_policy': 'All '
                                                                                             'papers: '
                                                                                             'Calculator '
                                                                                             'allowed'}}},
                     'A-Level': {   'AQA': {   'topics': [   'Atomic Structure',
                                                             'Amount of Substance',
                                                             'Bonding',
                                                             'Energetics',
                                                             'Kinetics',
                                                             'Chemical Equilibria and Le '
                                                             "Chatelier's Principle",
                                                             'Oxidation, Reduction and Redox '
                                                             'Equations',
                                                             'Thermodynamics',
                                                             'Rate Equations',
                                                             'Equilibrium Constant',
                                                             'Acid-base Equilibria'],
                                               'assessment_structure': {   'papers': 3,
                                                                           'duration_minutes': 120,
                                                                           'marks_per_paper': 100,
                                                                           'total_marks': 300,
                                                                           'calculator_policy': 'All '
                                                                                                'papers: '
                                                                                                'Calculator '
                                                                                                'allowed'}},
                                    'Edexcel': {   'topics': [   'Atomic Structure and the '
                                                                 'Periodic Table',
                                                                 'Bonding and Structure',
                                                                 'Redox I',
                                                                 'Inorganic Chemistry and the '
                                                                 'Periodic Table',
                                                                 'Formulae, Equations and Amounts '
                                                                 'of Substance',
                                                                 'Organic Chemistry I',
                                                                 'Modern Analytical Techniques I'],
                                                   'assessment_structure': {   'papers': 3,
                                                                               'duration_minutes': 120,
                                                                               'marks_per_paper': 100,
                                                                               'total_marks': 300,
                                                                               'calculator_policy': 'All '
                                                                                                    'papers: '
                                                                                                    'Calculator '
                                                                                                    'allowed'}},
                                    'OCR': {   'topics': [   'Development of Practical Skills in '
                                                             'Chemistry',
                                                             'Atoms, Bonds and Groups',
                                                             'Chains, Energy and Resources',
                                                             'Rings, Polymers and Analysis',
                                                             'Rates, Equilibrium and pH',
                                                             'Transition Elements and Organic '
                                                             'Nitrogen Chemistry'],
                                               'assessment_structure': {   'papers': 3,
                                                                           'duration_minutes': 135,
                                                                           'marks_per_paper': 100,
                                                                           'total_marks': 300,
                                                                           'calculator_policy': 'All '
                                                                                                'papers: '
                                                                                                'Calculator '
                                                                                                'allowed'}}}}}

QUESTION_TYPE_DISTRIBUTION = {'Mathematics': {'mcq': 0.2, 'calculation': 0.5, 'structured': 0.2, 'extended': 0.1},
 'Biology': {'mcq': 0.1, 'short_answer': 0.3, 'structured': 0.4, 'extended': 0.2},
 'Chemistry': {'mcq': 0.1, 'calculation': 0.4, 'structured': 0.3, 'extended': 0.2},
 'Physics': {'mcq': 0.1, 'calculation': 0.4, 'structured': 0.3, 'extended': 0.2}}

AVAILABLE_SUBJECTS = list(REAL_SUBJECTS_DATA.keys())
