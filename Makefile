PYTHON_BASE = python3.11
PYTHON = .venv_dados/bin/python
PIP = .venv_dados/bin/pip

.PHONY: ambiente instalar pipeline painel testes

ambiente:
	$(PYTHON_BASE) -m venv .venv_dados

instalar: ambiente
	$(PYTHON) -m pip install --upgrade pip
	$(PIP) install -r requirements.txt

pipeline:
	$(PYTHON) -m src.executar_pipeline

painel:
	$(PYTHON) -m streamlit run painel_streamlit.py

testes:
	$(PYTHON) -m pytest
