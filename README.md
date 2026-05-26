# Extrator de Dados de HTMLs do TJSP

Este projeto contém um script Python para processar arquivos HTML baixados do TJSP, extrair dados das decisões judiciais e gerar como saída:

- um arquivo `.csv` com os dados estruturados;
- uma pasta `output/` contendo um arquivo `.txt` para cada processo extraído.

O script processa todos os arquivos `.html` encontrados de forma recursiva dentro da pasta de entrada informada.

## Requisitos

É necessário ter Python 3 instalado e a biblioteca `beautifulsoup4`.

Instalação com `pip`:

```bash
pip install beautifulsoup4
```

Ou, usando Conda:

```bash
conda install beautifulsoup4
```

## Estrutura esperada dos arquivos

Organize os arquivos HTML em uma pasta de entrada. O script busca arquivos `.html` em todos os níveis internos dessa pasta.

Exemplo:

```text
projeto/
├── criar_csv_de_html.py
├── data/
│   └── tjsp/
│       ├── Furto/
│       │   ├── pagina_1.html
│       │   ├── pagina_2.html
│       │   └── ...
│       └── Trafico/
│           ├── pagina_1.html
│           ├── pagina_2.html
│           └── ...
└── resultados/
```

> Observação: o script identifica como `classe` o nome da pasta imediatamente anterior ao arquivo HTML. Essa informação é carregada internamente, embora não seja gravada no CSV final desta versão.

## Como usar

Execute o script informando dois argumentos:

```bash
python criar_csv_de_html.py <pastaentrada> <arquivosaida>
```

Onde:

- `<pastaentrada>` é o diretório onde estão os arquivos `.html`;
- `<arquivosaida>` é o caminho do arquivo de saída que será gerado.

Exemplo:

```bash
python criar_csv_de_html.py ./data/tjsp ./resultados/resultado.csv
```

Também é possível informar o nome de saída sem a extensão `.csv`:

```bash
python criar_csv_de_html.py ./data/tjsp ./resultados/resultado
```

Nesse caso, o script cria dois arquivos:

```text
resultados/
├── resultado
└── resultado.csv
```

Se o caminho informado já terminar em `.csv`, apenas o arquivo CSV será criado.

## Saídas geradas

Após a execução, serão gerados:

```text
resultados/
├── resultado.csv
└── output/
    ├── processo_1.txt
    ├── processo_2.txt
    └── ...
```

A pasta `output/` é criada no mesmo diretório do arquivo de saída informado.

Cada arquivo `.txt` contém o texto extraído de um processo. O CSV contém uma linha para cada processo extraído.

## Colunas do CSV

O arquivo CSV gerado contém as seguintes colunas:

- Data da decisão
- Número do processo
- Comarca
- Vara
- Nome do Juiz
- Nome completo do réu

## Exemplo completo

Considerando a seguinte estrutura:

```text
projeto/
├── criar_csv_de_html.py
└── data/
    └── tjsp/
        └── Furto/
            ├── pagina_1.html
            └── pagina_2.html
```

Execute:

```bash
python criar_csv_de_html.py ./data/tjsp ./resultado.csv
```

Resultado esperado:

```text
projeto/
├── resultado.csv
└── output/
    ├── 0000000-00.0000.0.00.0000.txt
    └── ...
```

## Ajuda

Para visualizar a mensagem de uso do próprio script, execute:

```bash
python criar_csv_de_html.py --help
```

ou:

```bash
python criar_csv_de_html.py help
```

## Observações importantes

- O script procura arquivos `.html` de forma recursiva dentro da pasta de entrada.
- A extração considera a seção HTML com o identificador `divDadosResultado`.
- Caso algum campo esperado não seja encontrado, o valor `N/A` será usado.
- O script evita erro em documentos incompletos usando uma leitura defensiva dos campos.
- Os arquivos `.txt` são salvos em UTF-8.
- O CSV é montado a partir dos campos encontrados no HTML, mantendo a lógica original de extração por posição no texto.
