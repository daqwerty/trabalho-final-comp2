"""Versao desktop

"""

# ========================================== #
#         VERSÃO EXCLUSIVA DESKTOP           #
# ========================================== #

import os
import sys
import random
try:
    import tkinter as tk
    from tkinter import ttk, messagebox
except ImportError as e:
    print(f"Erro ao importar as bibliotecas do sistema: {e}")
    input("Pressione ENTER para fechar...")
    sys.exit(1)

def obter_caminho_recurso(caminho_relativo):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, caminho_relativo)


CAMINHO_DADOS_DESKTOP = obter_caminho_recurso('pokedex.txt')

class Pokemon:
    """Guarda as estatísticas e informações do Pokémon"""
    def __init__(self, numero, nome, tipo1, tipo2, altura, peso, hp, atk, defense, spa, spd, spe):
        self.numero = numero
        self.nome = nome
        self.tipo1 = tipo1.lower()
        self.tipo2 = tipo2.lower() if tipo2 else ""
        self.altura = float(altura)
        self.peso = float(peso)
        self.hp = int(hp)
        self.atk = int(atk)
        self.defense = int(defense)
        self.spa = int(spa)
        self.spd = int(spd)
        self.spe = int(spe)
        self.bst = sum([self.hp, self.atk, self.defense, self.spa, self.spd, self.spe])
        self.geracao = self._definir_geracao()

    def _definir_geracao(self):
        try:
            num = int(self.numero)
            if num <= 151: return 1
            elif num <= 251: return 2
            elif num <= 386: return 3
            elif num <= 493: return 4
            elif num <= 649: return 5
            elif num <= 721: return 6
            elif num <= 809: return 7
            elif num <= 898: return 8
            else: return 9
        except ValueError:
            return 1

    def tem_tipo(self, tipo):
        return self.tipo1 == tipo.lower() or self.tipo2 == tipo.lower()

    def obter_tipos_set(self):
        return {self.tipo1, self.tipo2} - {""}


class Pokedex:
    """Carrega os Pokémon da pasta local do arquivo txt."""
    def __init__(self, caminho_arquivo=CAMINHO_DADOS_DESKTOP):
        self.caminho = caminho_arquivo
        self.pokemons = {}
        self.carregar_dados()

    def carregar_dados(self):
        if not os.path.exists(self.caminho):
            return
        with open(self.caminho, "r", encoding="utf-8") as f:
            linhas = f.readlines()
        for linha in linhas:
            linha = linha.strip()
            if not linha: continue
            try:
                dados = linha.split(",")
                pk = Pokemon(
                    numero=dados[0], nome=dados[1], tipo1=dados[2], tipo2=dados[3],
                    altura=dados[4], peso=dados[5], hp=dados[6], atk=dados[7],
                    defense=dados[8], spa=dados[9], spd=dados[10], spe=dados[11]
                )
                self.pokemons[pk.numero] = pk
            except Exception:
                continue


class JogoDesktop:
    """Janela principal"""
    def __init__(self, root, pokedex_obj):
        self.root = root
        self.root.title("Jogo de Adivinhação Pokémon")
        self.root.geometry("820x600")
        self.root.configure(bg="#f5f5f7")
        self.pokedex = pokedex_obj
        self.alvo = None
        self.tentativas = 0
        self.nomes_pokemon = sorted([pk.nome for pk in self.pokedex.pokemons.values()])

        # Configuração visual geral de widgets e elementos do Tkinter
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure("TCombobox", fieldbackground="white", background="#dddddd")

        lbl_titulo = tk.Label(root, text=" QUEM É ESSE POKÉMON?", font=("Segoe UI", 18, "bold"), fg="#2c3e50", bg="#f5f5f7")
        lbl_titulo.pack(pady=15)

        frame_config = tk.Frame(root, bg="#f5f5f7")
        frame_config.pack(pady=8)

        tk.Label(frame_config, text="Filtrar Geração:", font=("Segoe UI", 10, "bold"), fg="#34495e", bg="#f5f5f7").grid(row=0, column=0, padx=5)

        self.combo_gen = ttk.Combobox(frame_config, values=[
            'Todas as Gerações',
            'Apenas Gen 1 (Kanto)', 'Apenas Gen 2 (Johto)',
            'Apenas Gen 3 (Hoenn)', 'Apenas Gen 4 (Sinnoh)',
            'Apenas Gen 5 (Unova)', 'Apenas Gen 6 (Kalos)',
            'Apenas Gen 7 (Alola)', 'Apenas Gen 8 (Galar)',
            'Apenas Gen 9 (Paldea)'
        ], state="readonly", width=22, font=("Segoe UI", 10))
        self.combo_gen.current(0)
        self.combo_gen.grid(row=0, column=1, padx=5)

        self.btn_iniciar = tk.Button(frame_config, text="Começar Novo Jogo", bg="#2ecc71", fg="white", font=("Segoe UI", 10, "bold"), relief="flat", cursor="hand2", padx=12, pady=3)
        self.btn_iniciar.configure(command=self.iniciar_jogo)
        self.btn_iniciar.grid(row=0, column=2, padx=5)

        self.btn_pokedex_consulta = tk.Button(frame_config, text="Pokédex", bg="#e74c3c", fg="white", font=("Segoe UI", 10, "bold"), relief="flat", cursor="hand2", padx=12, pady=3)
        self.btn_pokedex_consulta.configure(command=self.abrir_pokedex_consulta)
        self.btn_pokedex_consulta.grid(row=0, column=3, padx=5)

        self.frame_status = tk.Frame(root, bg="#ffffff", bd=1, relief="solid")
        self.frame_status.pack(pady=10, fill="x", padx=30)

        self.lbl_status = tk.Label(self.frame_status, text="Escolha uma geração acima e clique em 'Começar Novo Jogo' para iniciar!", font=("Segoe UI", 11, "italic"), fg="#7f8c8d", bg="#ffffff", pady=8)
        self.lbl_status.pack(fill="x")

        frame_palpite = tk.Frame(root, bg="#f5f5f7")
        frame_palpite.pack(pady=10)

        tk.Label(frame_palpite, text="Seu Palpite:", font=("Segoe UI", 11, "bold"), fg="#2c3e50", bg="#f5f5f7").grid(row=0, column=0, padx=5)

        self.combo_palpite = ttk.Combobox(frame_palpite, values=self.nomes_pokemon, width=30, state="disabled", font=("Segoe UI", 11))
        self.combo_palpite.grid(row=0, column=1, padx=5)
        self.combo_palpite.bind('<Return>', lambda e: self.processar_palpite())

        self.btn_enviar = tk.Button(frame_palpite, text="Enviar Palpite", bg="#3498db", fg="white", font=("Segoe UI", 10, "bold"), relief="flat", state="disabled", padx=15, pady=3)
        self.btn_enviar.configure(command=self.processar_palpite)
        self.btn_enviar.grid(row=0, column=2, padx=10)

        lbl_sec = tk.Label(root, text="Dicas acumuladas", font=("Segoe UI", 11, "bold"), fg="#2c3e50", bg="#f5f5f7")
        lbl_sec.pack(anchor="w", padx=30, pady=(15, 5))

        self.style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#34495e", foreground="white")
        self.style.configure("Treeview", rowheight=28, font=("Segoe UI", 10))

        self.tree = ttk.Treeview(root, columns=("Tentativa", "Nome", "Geração", "Tamanho Nome", "Altura", "Peso", "Tipos"), show="headings")
        self.tree.heading("Tentativa", text="#")
        self.tree.heading("Nome", text="Nome")
        self.tree.heading("Geração", text="Geração")
        self.tree.heading("Tamanho Nome", text="Tam. Nome")
        self.tree.heading("Altura", text="Altura")
        self.tree.heading("Peso", text="Peso")
        self.tree.heading("Tipos", text="Tipos Acertados")

        self.tree.column("Tentativa", width=40, anchor="center")
        self.tree.column("Nome", width=110, anchor="center")
        self.tree.column("Geração", width=110, anchor="center")
        self.tree.column("Tamanho Nome", width=100, anchor="center")
        self.tree.column("Altura", width=90, anchor="center")
        self.tree.column("Peso", width=90, anchor="center")
        self.tree.column("Tipos", width=200, anchor="center")

        self.tree.pack(fill="both", expand=True, padx=30, pady=(0, 20))

    def abrir_pokedex_consulta(self):
        # Abre a Pokédex de consulta rápida do Desktop em uma nova aba/janela suspensa (Toplevel)
        janela_dex = tk.Toplevel(self.root)
        janela_dex.title("Pokédex Consulta")
        janela_dex.geometry("750x500")
        janela_dex.configure(bg="#fce4ec")

        todos_tipos = set()
        for pk in self.pokedex.pokemons.values():
            if pk.tipo1: todos_tipos.add(pk.tipo1)
            if pk.tipo2: todos_tipos.add(pk.tipo2)
        lista_tipos = ["Todos"] + sorted(list(todos_tipos))

        frame_filtros = tk.Frame(janela_dex, bg="#fce4ec")
        frame_filtros.pack(pady=10, fill="x", padx=15)

        tk.Label(frame_filtros, text="Geração:", font=("Segoe UI", 9, "bold"), bg="#fce4ec").grid(row=0, column=0, padx=5, sticky="w")
        combo_fil_gen = ttk.Combobox(frame_filtros, values=["Todas", "1", "2", "3", "4", "5", "6", "7", "8", "9"], state="readonly", width=8)
        combo_fil_gen.current(0)
        combo_fil_gen.grid(row=0, column=1, padx=5)

        tk.Label(frame_filtros, text="Tipo:", font=("Segoe UI", 9, "bold"), bg="#fce4ec").grid(row=0, column=2, padx=5, sticky="w")
        combo_fil_tipo = ttk.Combobox(frame_filtros, values=lista_tipos, state="readonly", width=12)
        combo_fil_tipo.current(0)
        combo_fil_tipo.grid(row=0, column=3, padx=5)

        tk.Label(frame_filtros, text="Ordenar por:", font=("Segoe UI", 9, "bold"), bg="#fce4ec").grid(row=0, column=4, padx=5, sticky="w")
        combo_fil_ordem = ttk.Combobox(frame_filtros, values=["Nº Pokédex", "Tamanho do Nome", "Altura", "Peso"], state="readonly", width=16)
        combo_fil_ordem.current(0)
        combo_fil_ordem.grid(row=0, column=5, padx=5)

        tree_dex = ttk.Treeview(janela_dex, columns=("Nº", "Nome", "Geração", "Tipos", "Altura", "Peso", "Tam. Nome"), show="headings")
        tree_dex.heading("Nº", text="Nº")
        tree_dex.heading("Nome", text="Nome")
        tree_dex.heading("Geração", text="Geração")
        tree_dex.heading("Tipos", text="Tipos")
        tree_dex.heading("Altura", text="Altura")
        tree_dex.heading("Peso", text="Peso")
        tree_dex.heading("Tam. Nome", text="Tam. Nome")

        tree_dex.column("Nº", width=55, anchor="center")
        tree_dex.column("Nome", width=130, anchor="w")
        tree_dex.column("Geração", width=70, anchor="center")
        tree_dex.column("Tipos", width=140, anchor="center")
        tree_dex.column("Altura", width=80, anchor="center")
        tree_dex.column("Peso", width=80, anchor="center")
        tree_dex.column("Tam. Nome", width=90, anchor="center")

        scrollbar = ttk.Scrollbar(janela_dex, orient="vertical", command=tree_dex.yview)
        tree_dex.configure(yscrollcommand=scrollbar.set)
        tree_dex.pack(side="left", fill="both", expand=True, padx=(15,0), pady=15)
        scrollbar.pack(side="right", fill="y", pady=15, padx=(0,15))

        def filtrar_e_atualizar_tabela(*args):
            for item in tree_dex.get_children():
                tree_dex.delete(item)
            pokes = list(self.pokedex.pokemons.values())

            val_gen = combo_fil_gen.get()
            if val_gen != "Todas":
                pokes = [p for p in pokes if p.geracao == int(val_gen)]

            val_tipo = combo_fil_tipo.get().lower()
            if val_tipo != "todos":
                pokes = [p for p in pokes if p.tem_tipo(val_tipo)]

            val_ordem = combo_fil_ordem.get()
            if val_ordem == "Nº Pokédex":
                pokes.sort(key=lambda p: int(p.numero))
            elif val_ordem == "Tamanho do Nome":
                pokes.sort(key=lambda p: len(p.nome))
            elif val_ordem == "Altura":
                pokes.sort(key=lambda p: p.altura)
            elif val_ordem == "Peso":
                pokes.sort(key=lambda p: p.peso)

            for p in pokes:
                tipos_str = f"{p.tipo1.upper()}" + (f" / {p.tipo2.upper()}" if p.tipo2 else "")
                tree_dex.insert("", "end", values=(f"#{p.numero}", p.nome, f"Gen {p.geracao}", tipos_str, f"{p.altura}m", f"{p.peso}kg", f"{len(p.nome)} let."))

        combo_fil_gen.bind("<<ComboboxSelected>>", filtrar_e_atualizar_tabela)
        combo_fil_tipo.bind("<<ComboboxSelected>>", filtrar_e_atualizar_tabela)
        combo_fil_ordem.bind("<<ComboboxSelected>>", filtrar_e_atualizar_tabela)
        filtrar_e_atualizar_tabela()

    def iniciar_jogo(self):
        if not self.pokedex.pokemons:
            messagebox.showerror("Erro", "Não foi possível encontrar o arquivo 'pokedex.txt'")
            return
        idx = self.combo_gen.current()
        if idx == 0:
            pokemons_elegiveis = list(self.pokedex.pokemons.values())
            self.combo_palpite['values'] = self.nomes_pokemon
            texto_inicio = "Jogo Iniciado! O Pokémon pode ser de qualquer geração."
        else:
            pokemons_elegiveis = [pk for pk in self.pokedex.pokemons.values() if pk.geracao == idx]
            self.combo_palpite['values'] = sorted([pk.nome for pk in pokemons_elegiveis])
            texto_inicio = f"Jogo Iniciado! O Pokémon pertence à Geração {idx}."

        self.alvo = random.choice(pokemons_elegiveis)
        self.tentativas = 0
        self.combo_palpite.configure(state="normal")
        self.combo_palpite.set("")
        self.btn_enviar.configure(state="normal", bg="#3498db")
        self.lbl_status.config(text=texto_inicio, fg="#27ae60")

        for item in self.tree.get_children():
            self.tree.delete(item)

    def processar_palpite(self):
        palpite_txt = self.combo_palpite.get().strip().capitalize()
        if not palpite_txt: return
        self.combo_palpite.set("")

        pk_palpite = next((p for p in self.pokedex.pokemons.values() if p.nome.lower() == palpite_txt.lower()), None)
        if not pk_palpite:
            messagebox.showwarning("Atenção", "Pokémon não encontrado!")
            return

        self.tentativas += 1
        if pk_palpite.nome.lower() == self.alvo.nome.lower():
            self.lbl_status.config(text=f"🏆 VOCÊ VENCEU! O Pokémon misterioso era o {self.alvo.nome}! ({self.tentativas} tentativas)", fg="#27ae60")
            self.combo_palpite.configure(state="disabled")
            self.btn_enviar.configure(state="disabled", bg="#bdc3c7")
            messagebox.showinfo("Vitória!", f"Parabéns! Você descobriu o {self.alvo.nome} em {self.tentativas} tentativas!")
            return

        g_txt = f"✅ Correto (Gen {self.alvo.geracao})" if pk_palpite.geracao == self.alvo.geracao else f"❌ {">" if pk_palpite.geracao < self.alvo.geracao else "<"} (Gen {pk_palpite.geracao})"
        l_txt = f"✅ Correto ({len(self.alvo.nome)} let.)" if len(pk_palpite.nome) == len(self.alvo.nome) else f"❌ {">" if len(pk_palpite.nome) < len(self.alvo.nome) else "<"} ({len(pk_palpite.nome)} let.)"
        a_txt = f"✅ {self.alvo.altura}m" if pk_palpite.altura == self.alvo.altura else f"({">" if pk_palpite.altura < self.alvo.altura else "<"}) {pk_palpite.altura}m"
        p_txt = f"✅ {self.alvo.peso}kg" if pk_palpite.peso == self.alvo.peso else f"({">" if pk_palpite.peso < self.alvo.peso else "<"}) {pk_palpite.peso}kg"

        tipos_palp = [t for t in [pk_palpite.tipo1, pk_palpite.tipo2] if t]
        tipos_feedback = [f"{t.upper()} (✅)" if t in self.alvo.obter_tipos_set() else f"{t.upper()} (❌)" for t in tipos_palp]

        self.tree.insert("", 0, values=(f"{self.tentativas}", pk_palpite.nome, g_txt, l_txt, a_txt, p_txt, " | ".join(tipos_feedback)))
        self.lbl_status.config(text=f"Tentativa #{self.tentativas} enviada com dicas!", fg="#d35400")

# Bloco de inicialização autossuficiente para execução em ambiente local

pk_manager = Pokedex()
root = tk.Tk()
app = JogoDesktop(root, pk_manager)
root.mainloop()