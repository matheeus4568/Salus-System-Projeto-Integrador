#constants.py

#FUNCIONARIOS

CHOICES_FUNCAO = {
    "admin": "Administrador",
    "funcionario": "Funcionário",
    "gestor": "Gestor",
}

#PACIENTES

ESPECIFICIDADES_ICONS = {
    "idoso": "icon-sixty-plus",
    "bebê": "icon-child",
    "criança": "icon-child",
    "gestante": "icon-pregnancy",
    "alergico": "icon-alergic-hand",
    "oncologico": "icon-ribbon",
    "pcd": "icon-wheelchair-user",
}

CHOICES_SEXO = {
    "masculino": "Masculino",
    "feminino": "Feminino",
    "outro": "Outro",
}

CHOICES_RAÇA_COR = {
    "branca": "Branca",
    "preta": "Preta",
    "parda": "Parda",
    "amarela": "Amarela",
    "indigena": "Indígena",
}


CHOICES_ESTADOS = {
    "RN": "Rio Grande do Norte",
    "PB": "Paraíba",
    "PE": "Pernambuco",
}

# O município começa com o código do estado (ou uma sigla que você usar)
CHOICES_MUNICIPIOS = {
    "RN_2408102": "Natal",
    "RN_2408103": "Parnamirim",
    "RN_2408105": "Macaíba",
    "PB_2507507": "João Pessoa",
}

# O bairro começa com o código do município
CHOICES_BAIRROS = {
    "RN_2408102_centro": "Centro",
    "RN_2408102_ponta_negra": "Ponta Negra",
    "RN_2408103_centro": "Centro",
}

CHOICES_ALERGIAS = {
    "poeira": "Poeira / Ácaros",
    "pelo_animal": "Pelo de animais",
    "pollen": "Pólen",
    "latex": "Látex",
    "penicilina": "Penicilina",
    "dipirona": "Dipirona",
    "frutos_mar": "Frutos do mar",
    "leite": "Leite",
    "ovo": "Ovo",
    "amendoim": "Amendoim",
}

CHOICES_DEFICIENCIAS = {
    "visual": "Visual",
    "auditiva": "Auditiva",
    "fisica": "Física",
    "intelectual": "Intelectual",
    "psicossocial": "Psicossocial",
    "autismo": "Transtorno do Espectro Autista (TEA)",
    "multipla": "Múltipla",
}


#REQUISIÇÕES


CHOICES_PRIORIDADE = {
    "eletiva": "Eletiva",
    "urgencia": "Urgência",
}
CHOICES_STATUS = {
    "pendente": "Pendente",
    "marcada": "Marcada",
    "encerrada": "Encerrada",
    "cancelada": "Cancelada",
}

CHOICES_CID = {
    # Infectológicas
    "A00": "Cólera",
    "A01": "Febre tifoide e paratifoide",
    "A09": "Diarreia e gastroenterite de origem infecciosa",
    "A15": "Tuberculose respiratória",
    "A36": "Difteria",
    "A37": "Coqueluche",
    "A90": "Dengue",
    "B01": "Varicela (catapora)",
    "B05": "Sarampo",
    "B16": "Hepatite B aguda",
    "B19": "Hepatite viral não especificada",
    "B20": "Doença pelo HIV resultando em doenças infecciosas e parasitárias",
    "B34": "Infecção viral não especificada",
    "B35": "Dermatofitose",
    "B37": "Candidíase",
    "B86": "Escabiose (sarna)",
    "A46": "Erisipela",
    "A69": "Outras infecções por espiroquetas",
    "A91": "Dengue hemorrágica",
    # Oncológicas
    "C50": "Neoplasia maligna da mama",
    "C53": "Neoplasia maligna do colo do útero",
    "C61": "Neoplasia maligna da próstata",
    "C18": "Neoplasia maligna do cólon",
    "C34": "Neoplasia maligna dos brônquios e pulmões",
    "C44": "Neoplasia maligna da pele",
    "C73": "Neoplasia maligna da tireoide",
    "C81": "Linfoma de Hodgkin",
    "C91": "Leucemia linfoide",
    # Endócrinas e metabólicas
    "E10": "Diabetes mellitus tipo 1",
    "E11": "Diabetes mellitus tipo 2",
    "E66": "Obesidade",
    "E03": "Hipotireoidismo",
    "E05": "Tireotoxicose (hipertireoidismo)",
    "E78": "Distúrbios do metabolismo de lipoproteínas",
    "E55": "Deficiência de vitamina D",
    "E61": "Deficiência de outros elementos nutricionais",
    # Cardiovasculares
    "I10": "Hipertensão essencial (primária)",
    "I21": "Infarto agudo do miocárdio",
    "I25": "Doença isquêmica crônica do coração",
    "I50": "Insuficiência cardíaca",
    "I64": "Acidente vascular cerebral não especificado",
    "I83": "Varizes dos membros inferiores",
    "I87": "Trombose venosa",
    # Respiratórias
    "J45": "Asma",
    "J44": "Doença pulmonar obstrutiva crônica",
    "J18": "Pneumonia por micro-organismo não especificado",
    "J30": "Rinite alérgica",
    "J06": "Infecções agudas das vias aéreas superiores",
    # Digestivas
    "K21": "Doença de refluxo gastroesofágico",
    "K29": "Gastrite e duodenite",
    "K35": "Apendicite aguda",
    "K40": "Hérnia inguinal",
    "K57": "Doença diverticular do intestino",
    "K80": "Colelitíase",
    # Renais e geniturinárias
    "N18": "Doença renal crônica",
    "N39": "Outros transtornos do trato urinário",
    "N20": "Cálculo do rim e do ureter",
    "N40": "Hiperplasia da próstata",
    # Osteomusculares
    "M54": "Dorsalgia",
    "M17": "Gonartrose (artrose do joelho)",
    "M75": "Lesões do ombro",
    "M79": "Outros transtornos dos tecidos moles",
    "M80": "Osteoporose com fratura patológica",
    # Mentais e comportamentais
    "F32": "Episódios depressivos",
    "F41": "Outros transtornos ansiosos",
    "F20": "Esquizofrenia",
    "F10": "Transtornos mentais por uso de álcool",
    # Neurológicas
    "G40": "Epilepsia",
    "G43": "Enxaqueca",
    "G20": "Doença de Parkinson",
    "G30": "Doença de Alzheimer",
    # Pele
    "L20": "Dermatite atópica",
    "L40": "Psoríase",
    "L50": "Urticária",
    # Oftalmológicas / otorrinolaringológicas
    "H25": "Catarata senil",
    "H40": "Glaucoma",
    "H66": "Otite média supurativa",
    "H81": "Transtornos da função vestibular",
    # Congênitas / pediátricas
    "Q90": "Síndrome de Down",
    "P07": "Transtornos relacionados à prematuridade",
    "R62": "Retardo do desenvolvimento fisiológico normal",
    "R63": "Sintomas e sinais relativos à ingestão de alimentos e líquidos",
}

CHOICES_PROCEDIMENTO = {
    # Procedimentos clínicos / ambulatoriais
    "0309050022": "Acupuntura com inserção de agulhas",
    "0101040059": "Administração de vitamina A",
    "0301100047": "Cateterismo vesical de alívio",
    "0303080019": "Cauterização química de pequenas lesões",
    "0401020177": "Cirurgia de unha (cantoplastia)",
    "0301100063": "Cuidado de estomas",
    "0301100276": "Curativo especial",
    "0401010031": "Drenagem de abscesso",
    "0211020036": "Eletrocardiograma",
    "0201020033": "Coleta de citopatológico de colo uterino",
    "0211060100": "Exame de fundo de olho (Fundoscopia)",
    "0301040095": "Exame do pé diabético",
    "0401010074": "Exérese / Biópsia / Punição de tumores superficiais de pele",
    "0303090030": "Infiltração em cavidade sinovial",
    "0401010112": "Remoção de corpo estranho subcutâneo",
    # Cirúrgicos
    "0407030018": "Anastomose bileo-digestiva",
    "0407020039": "Apendicectomia",
    "0211020010": "Cateterismo cardíaco",
    "0407030026": "Colecistectomia",
    "0406020124": "Embolectomia arterial",
    "0407010030": "Herniorrafia inguinal",
    "0407040035": "Histerectomia abdominal",
    "0407050026": "Mastectomia",
    "0407060018": "Prostatectomia",
    "0407070012": "Tireoidectomia parcial",
    "0407080019": "Artroplastia de joelho",
    "0407090015": "Correção de fratura de fêmur",
    "0407100013": "Catarata - facectomia com implante de lente intraocular",
    # Exames e diagnósticos
    "0201010015": "Coleta de material para exame laboratorial",
    "0202010010": "Hemograma completo",
    "0202020017": "Glicemia capilar",
    "0202030013": "Teste rápido de HIV",
    "0202040010": "Teste de gravidez",
    "0203010019": "Ultrassonografia abdominal total",
    "0203020015": "Ultrassonografia obstétrica",
    "0203030011": "Mamografia bilateral",
    "0203040018": "Radiografia de tórax",
    "0203050014": "Tomografia computadorizada de crânio",
    "0203060010": "Ressonância magnética de coluna lombar",
    "0203070017": "Endoscopia digestiva alta",
    "0203080013": "Colonoscopia",
    "0203090010": "Eletroencefalograma",
    "0203100016": "Espirometria",
    # Atenção primária / promoção
    "0101010012": "Consulta médica em atenção primária",
    "0101020019": "Consulta odontológica",
    "0101030015": "Consulta de enfermagem",
    "0101050016": "Visita domiciliar",
    "0101060012": "Aferição de pressão arterial",
    "0101070019": "Aplicação de vacina",
    "0101080015": "Curativo simples",
    "0101090011": "Nebulização",
    "0101100018": "Sutura de ferimento",
    "0101110014": "Retirada de pontos",
    # Reabilitação
    "0304010012": "Fisioterapia motora",
    "0304020019": "Fisioterapia respiratória",
    "0304030015": "Terapia ocupacional",
    "0304040011": "Fonoaudiologia",
    "0304050018": "Psicoterapia individual",
    # Saúde bucal
    "0305010016": "Restauração dentária",
    "0305020012": "Extração dentária",
    "0305030019": "Tratamento de canal",
    "0305040015": "Profilaxia e aplicação de flúor",
    "0305050011": "Periodontia",
}

UNIDADES_RN = {
    # Natal
    "2408102": "Hospital Universitário Onofre Lopes (HUOL) - Natal",
    "2408103": "Hospital Monsenhor Walfredo Gurgel - Natal",
    "2408104": "Maternidade Escola Januário Cicco - Natal",
    "2408105": "UBS Alecrim - Natal",
    "2408106": "UBS Cidade da Esperança - Natal",
    "2408107": "UBS Planalto - Natal",
    "2408111": "UBS Pajuçara - Natal",
    "2408112": "UBS Ponta Negra - Natal",
    "2408113": "UBS Quintas - Natal",
    "2408114": "UBS Felipe Camarão - Natal",
    "2408115": "Hospital Infantil Varela Santiago - Natal",
    "2408116": "Hospital Giselda Trigueiro - Natal",
    "2408117": "Hospital Santa Catarina - Natal",
    "2408118": "Instituto de Medicina Tropical do RN - Natal",
    "2408119": "Centro de Reabilitação Infantil (CRI) - Natal",
    # Região Metropolitana
    "2408110": "UBS Centro - Parnamirim",
    "2408120": "UBS Nova Parnamirim - Parnamirim",
    "2408121": "Hospital Deoclécio Marques - Parnamirim",
    "2408122": "UBS São Gonçalo do Amarante",
    "2408123": "UBS Macaíba",
    "2408124": "UBS Extremoz",
    "2408125": "UBS Ceará-Mirim",
    # Mossoró e região
    "2408108": "Hospital Regional Tarcísio Maia - Mossoró",
    "2408126": "UBS Centro - Mossoró",
    "2408127": "Hospital Wilson Rosado - Mossoró",
    "2408128": "UBS Areia Branca",
    "2408129": "UBS Baraúna",
    # Seridó / Caicó
    "2408109": "Hospital Regional de Caicó - Caicó",
    "2408130": "UBS Centro - Caicó",
    "2408131": "Hospital do Seridó - Caicó",
    "2408132": "UBS Currais Novos",
    "2408133": "Hospital Regional Mariano Coelho - Currais Novos",
    # Oeste / Alto Oeste
    "2408134": "Hospital Regional Cleodon Carlos de Andrade - Pau dos Ferros",
    "2408135": "UBS Centro - Pau dos Ferros",
    "2408136": "UBS Alexandria",
    "2408137": "UBS São Miguel",
    "2408138": "UBS Portalegre",
    "2408139": "UBS Luís Gomes",
    "2408140": "UBS Marcelino Vieira",
    "2408141": "UBS Tenente Ananias",
    "2408142": "Hospital Regional de Assu",
    "2408143": "UBS Apodi",
    "2408144": "UBS Caraúbas",
    # Agreste / Litoral
    "2408145": "UBS Santa Cruz",
    "2408146": "UBS Tangará",
    "2408147": "UBS Nova Cruz",
    "2408148": "UBS Santo Antônio",
    "2408149": "UBS João Câmara",
    "2408150": "UBS Touros",
    "2408151": "UBS São José de Mipibu",
    "2408152": "UBS Nísia Floresta",
    "2408153": "UBS Goianinha",
    "2408154": "UBS Canguaretama",
}

PROFISSIONAIS_AUTORIZADOS = {
    # HUOL - Natal (2408102)
    "700000000000001": {
        "nome": "Dr. João Silva",
        "cbo": "225142",
        "cbo_descricao": "Médico da Estratégia Saúde da Família",
        "unidade_cnes": "2408102",
    },
    "700000000000002": {
        "nome": "Dra. Maria Souza",
        "cbo": "225125",
        "cbo_descricao": "Médico Clínico",
        "unidade_cnes": "2408102",
    },
    "700000000000005": {
        "nome": "Dr. Pedro Almeida",
        "cbo": "225135",
        "cbo_descricao": "Médico Cardiologista",
        "unidade_cnes": "2408102",
    },
    "700000000000006": {
        "nome": "Dra. Fernanda Costa",
        "cbo": "225151",
        "cbo_descricao": "Médico Pediatra",
        "unidade_cnes": "2408102",
    },
    # Walfredo Gurgel - Natal (2408103)
    "700000000000003": {
        "nome": "Dr. Carlos Pereira",
        "cbo": "225125",
        "cbo_descricao": "Médico Clínico",
        "unidade_cnes": "2408103",
    },
    "700000000000007": {
        "nome": "Dra. Juliana Rocha",
        "cbo": "225285",
        "cbo_descricao": "Médico Ortopedista",
        "unidade_cnes": "2408103",
    },
    "700000000000008": {
        "nome": "Dr. Rafael Nunes",
        "cbo": "225250",
        "cbo_descricao": "Médico Cirurgião Geral",
        "unidade_cnes": "2408103",
    },
    # Januário Cicco - Natal (2408104)
    "700000000000009": {
        "nome": "Dra. Camila Freitas",
        "cbo": "225250",
        "cbo_descricao": "Médico Ginecologista e Obstetra",
        "unidade_cnes": "2408104",
    },
    "700000000000010": {
        "nome": "Dr. Lucas Martins",
        "cbo": "225151",
        "cbo_descricao": "Médico Pediatra",
        "unidade_cnes": "2408104",
    },
    # UBS Alecrim - Natal (2408105)
    "700000000000004": {
        "nome": "Dra. Ana Lima",
        "cbo": "225142",
        "cbo_descricao": "Médico da Estratégia Saúde da Família",
        "unidade_cnes": "2408105",
    },
    "700000000000011": {
        "nome": "Enf. Patrícia Gomes",
        "cbo": "223505",
        "cbo_descricao": "Enfermeiro da Estratégia Saúde da Família",
        "unidade_cnes": "2408105",
    },
    "700000000000012": {
        "nome": "Dr. Bruno Carvalho",
        "cbo": "225125",
        "cbo_descricao": "Médico Clínico",
        "unidade_cnes": "2408105",
    },
    # UBS Cidade da Esperança - Natal (2408106)
    "700000000000013": {
        "nome": "Dra. Larissa Mendes",
        "cbo": "225142",
        "cbo_descricao": "Médico da Estratégia Saúde da Família",
        "unidade_cnes": "2408106",
    },
    "700000000000014": {
        "nome": "Enf. Marcos Vinícius",
        "cbo": "223505",
        "cbo_descricao": "Enfermeiro da Estratégia Saúde da Família",
        "unidade_cnes": "2408106",
    },
    # UBS Planalto - Natal (2408107)
    "700000000000015": {
        "nome": "Dr. Thiago Barbosa",
        "cbo": "225142",
        "cbo_descricao": "Médico da Estratégia Saúde da Família",
        "unidade_cnes": "2408107",
    },
    # UBS Pajuçara - Natal (2408111)
    "700000000000016": {
        "nome": "Dra. Renata Lopes",
        "cbo": "225142",
        "cbo_descricao": "Médico da Estratégia Saúde da Família",
        "unidade_cnes": "2408111",
    },
    # Hospital Infantil Varela Santiago - Natal (2408115)
    "700000000000017": {
        "nome": "Dr. Eduardo Siqueira",
        "cbo": "225151",
        "cbo_descricao": "Médico Pediatra",
        "unidade_cnes": "2408115",
    },
    # Hospital Giselda Trigueiro - Natal (2408116)
    "700000000000018": {
        "nome": "Dra. Beatriz Fontes",
        "cbo": "225125",
        "cbo_descricao": "Médico Infectologista",
        "unidade_cnes": "2408116",
    },
    # Parnamirim (2408120 / 2408121)
    "700000000000019": {
        "nome": "Dr. Felipe Andrade",
        "cbo": "225142",
        "cbo_descricao": "Médico da Estratégia Saúde da Família",
        "unidade_cnes": "2408120",
    },
    "700000000000020": {
        "nome": "Dra. Sabrina Duarte",
        "cbo": "225125",
        "cbo_descricao": "Médico Clínico",
        "unidade_cnes": "2408121",
    },
    # Mossoró (2408108 / 2408126 / 2408127)
    "700000000000021": {
        "nome": "Dr. Gustavo Bezerra",
        "cbo": "225125",
        "cbo_descricao": "Médico Clínico",
        "unidade_cnes": "2408108",
    },
    "700000000000022": {
        "nome": "Dra. Aline Cavalcanti",
        "cbo": "225285",
        "cbo_descricao": "Médico Ortopedista",
        "unidade_cnes": "2408108",
    },
    "700000000000023": {
        "nome": "Dr. Henrique Sales",
        "cbo": "225142",
        "cbo_descricao": "Médico da Estratégia Saúde da Família",
        "unidade_cnes": "2408126",
    },
    # Caicó / Currais Novos (2408109 / 2408130 / 2408133)
    "700000000000024": {
        "nome": "Dra. Mariana Dantas",
        "cbo": "225125",
        "cbo_descricao": "Médico Clínico",
        "unidade_cnes": "2408109",
    },
    "700000000000025": {
        "nome": "Dr. Otávio Medeiros",
        "cbo": "225142",
        "cbo_descricao": "Médico da Estratégia Saúde da Família",
        "unidade_cnes": "2408130",
    },
    "700000000000026": {
        "nome": "Dra. Priscila Araújo",
        "cbo": "225151",
        "cbo_descricao": "Médico Pediatra",
        "unidade_cnes": "2408133",
    },
    # Pau dos Ferros e Alto Oeste (2408134 / 2408135 / 2408136)
    "700000000000027": {
        "nome": "Dr. Francisco das Chagas",
        "cbo": "225125",
        "cbo_descricao": "Médico Clínico",
        "unidade_cnes": "2408134",
    },
    "700000000000028": {
        "nome": "Dra. Vitória Régia",
        "cbo": "225142",
        "cbo_descricao": "Médico da Estratégia Saúde da Família",
        "unidade_cnes": "2408135",
    },
    "700000000000029": {
        "nome": "Enf. Samuel Oliveira",
        "cbo": "223505",
        "cbo_descricao": "Enfermeiro da Estratégia Saúde da Família",
        "unidade_cnes": "2408136",
    },
    # Assu / Apodi (2408142 / 2408143)
    "700000000000030": {
        "nome": "Dr. Leonardo Paz",
        "cbo": "225125",
        "cbo_descricao": "Médico Clínico",
        "unidade_cnes": "2408142",
    },
    "700000000000031": {
        "nome": "Dra. Clarice Fernandes",
        "cbo": "225142",
        "cbo_descricao": "Médico da Estratégia Saúde da Família",
        "unidade_cnes": "2408143",
    },
    # Agreste / Litoral (2408145 / 2408149 / 2408151)
    "700000000000032": {
        "nome": "Dr. Alexandre Peixoto",
        "cbo": "225125",
        "cbo_descricao": "Médico Clínico",
        "unidade_cnes": "2408145",
    },
    "700000000000033": {
        "nome": "Dra. Isabela Monteiro",
        "cbo": "225142",
        "cbo_descricao": "Médico da Estratégia Saúde da Família",
        "unidade_cnes": "2408149",
    },
    "700000000000034": {
        "nome": "Dr. Vitor Hugo",
        "cbo": "225151",
        "cbo_descricao": "Médico Pediatra",
        "unidade_cnes": "2408151",
    },
}

PROFISSIONAL_UNIDADE_MAP = {
    cns: dados["unidade_cnes"]
    for cns, dados in PROFISSIONAIS_AUTORIZADOS.items()
}