from abc import ABC, abstractmethod
from datetime import datetime
import textwrap
from typing import List, Dict, Optional

def normalizar_cpf(cpf: str) -> str:
    """Remove caracteres não numéricos do CPF."""
    return ''.join(filter(str.isdigit, cpf))

def validar_cpf(cpf: str) -> bool:
    """Valida se o CPF tem 11 dígitos numéricos."""
    return len(cpf) == 11 and cpf.isdigit()

def mensagem(msg: str, tipo: str = "info"):
    """Centraliza e padroniza mensagens do sistema."""
    tipos = {
        "erro": "@@@",
        "sucesso": "===",
        "info": "---"
    }
    print(f"\n{tipos.get(tipo, '---')} {msg} {tipos.get(tipo, '---')}")

class Cliente:
    """Representa um cliente genérico do banco."""
    def __init__(self, endereco: str):
        self.endereco = endereco
        self.contas: List[Conta] = []

    def realizar_transacao(self, conta: 'Conta', transacao: 'Transacao'):
        """Executa uma transação em uma conta."""
        transacao.registrar(conta)

    def adicionar_conta(self, conta: 'Conta'):
        """Adiciona uma conta ao cliente."""
        self.contas.append(conta)

class PessoaFisica(Cliente):
    """Representa um cliente pessoa física."""
    def __init__(self, nome: str, data_nascimento: str, cpf: str, endereco: str):
        super().__init__(endereco)
        self.nome = nome
        self.data_nascimento = data_nascimento
        self.cpf = cpf

class Conta:
    """Classe base para contas bancárias."""
    def __init__(self, numero: int, cliente: Cliente):
        self._saldo = 0.0
        self._numero = numero
        self._agencia = "0001"
        self._cliente = cliente
        self._historico = Historico()

    @classmethod
    def nova_conta(cls, cliente: Cliente, numero: int) -> 'Conta':
        """Cria uma nova conta."""
        return cls(numero, cliente)

    @property
    def saldo(self) -> float:
        return self._saldo

    @property
    def numero(self) -> int:
        return self._numero

    @property
    def agencia(self) -> str:
        return self._agencia

    @property
    def cliente(self) -> Cliente:
        return self._cliente

    @property
    def historico(self) -> 'Historico':
        return self._historico

    def sacar(self, valor: float) -> bool:
        if valor <= 0:
            mensagem("Operação falhou! O valor informado é inválido.", "erro")
            return False
        if valor > self._saldo:
            mensagem("Operação falhou! Você não tem saldo suficiente.", "erro")
            return False
        self._saldo -= valor
        mensagem("Saque realizado com sucesso!", "sucesso")
        return True

    def depositar(self, valor: float) -> bool:
        if valor <= 0:
            mensagem("Operação falhou! O valor informado é inválido.", "erro")
            return False
        self._saldo += valor
        mensagem("Depósito realizado com sucesso!", "sucesso")
        return True

class ContaCorrente(Conta):
    """Conta corrente com limite de saque e valor."""
    def __init__(self, numero: int, cliente: Cliente, limite: float = 500, limite_saques: int = 3):
        super().__init__(numero, cliente)
        self._limite = limite
        self._limite_saques = limite_saques

    def sacar(self, valor: float) -> bool:
        numero_saques = len([t for t in self.historico.transacoes if t["tipo"] == Saque.__name__])
        if valor > self._limite:
            mensagem("Operação falhou! O valor do saque excede o limite.", "erro")
            return False
        if numero_saques >= self._limite_saques:
            mensagem("Operação falhou! Número máximo de saques excedido.", "erro")
            return False
        return super().sacar(valor)

    def __str__(self) -> str:
        return f"""\
Agência:\t{self.agencia}
C/C:\t\t{self.numero}
Titular:\t{self.cliente.nome}
"""

class Historico:
    """Armazena o histórico de transações de uma conta."""
    def __init__(self):
        self._transacoes: List[Dict] = []

    @property
    def transacoes(self) -> List[Dict]:
        return self._transacoes

    def adicionar_transacao(self, transacao: 'Transacao'):
        self._transacoes.append({
            "tipo": transacao.__class__.__name__,
            "valor": transacao.valor,
            "data": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
        })

class Transacao(ABC):
    """Classe abstrata para transações."""
    @property
    @abstractmethod
    def valor(self) -> float:
        pass

    @abstractmethod
    def registrar(self, conta: Conta):
        pass

class Saque(Transacao):
    """Transação de saque."""
    def __init__(self, valor: float):
        self._valor = valor

    @property
    def valor(self) -> float:
        return self._valor

    def registrar(self, conta: Conta):
        if conta.sacar(self.valor):
            conta.historico.adicionar_transacao(self)

class Deposito(Transacao):
    """Transação de depósito."""
    def __init__(self, valor: float):
        self._valor = valor

    @property
    def valor(self) -> float:
        return self._valor

    def registrar(self, conta: Conta):
        if conta.depositar(self.valor):
            conta.historico.adicionar_transacao(self)

def menu() -> str:
    menu = """\n
    ================ MENU ================
    [d]\tDepositar
    [s]\tSacar
    [e]\tExtrato
    [nc]\tNova conta
    [lc]\tListar contas
    [nu]\tNovo usuário
    [q]\tSair
    => """
    return input(textwrap.dedent(menu))

def filtrar_cliente(cpf: str, clientes: Dict[str, PessoaFisica]) -> Optional[PessoaFisica]:
    cpf = normalizar_cpf(cpf)
    return clientes.get(cpf)

def recuperar_conta_cliente(cliente: Cliente) -> Optional[Conta]:
    if not cliente.contas:
        mensagem("Cliente não possui conta!", "erro")
        return None
    if len(cliente.contas) > 1:
        print("Contas disponíveis:")
        for idx, conta in enumerate(cliente.contas, 1):
            print(f"{idx} - Agência: {conta.agencia} Conta: {conta.numero}")
        escolha = input("Escolha o número da conta: ")
        try:
            idx = int(escolha) - 1
            return cliente.contas[idx]
        except (ValueError, IndexError):
            mensagem("Escolha inválida!", "erro")
            return None
    return cliente.contas[0]

def depositar(clientes: Dict[str, PessoaFisica]):
    cpf = input("Informe o CPF do cliente: ")
    cliente = filtrar_cliente(cpf, clientes)
    if not cliente:
        mensagem("Cliente não encontrado!", "erro")
        return
    try:
        valor = float(input("Informe o valor do depósito: "))
    except ValueError:
        mensagem("Valor inválido!", "erro")
        return
    if valor <= 0:
        mensagem("Valor do depósito deve ser positivo!", "erro")
        return
    transacao = Deposito(valor)
    conta = recuperar_conta_cliente(cliente)
    if conta:
        cliente.realizar_transacao(conta, transacao)

def sacar(clientes: Dict[str, PessoaFisica]):
    cpf = input("Informe o CPF do cliente: ")
    cliente = filtrar_cliente(cpf, clientes)
    if not cliente:
        mensagem("Cliente não encontrado!", "erro")
        return
    try:
        valor = float(input("Informe o valor do saque: "))
    except ValueError:
        mensagem("Valor inválido!", "erro")
        return
    if valor <= 0:
        mensagem("Valor do saque deve ser positivo!", "erro")
        return
    confirmacao = input(f"Confirma o saque de R$ {valor:.2f}? (s/n): ").strip().lower()
    if confirmacao != "s":
        mensagem("Operação de saque cancelada.", "info")
        return
    transacao = Saque(valor)
    conta = recuperar_conta_cliente(cliente)
    if conta:
        cliente.realizar_transacao(conta, transacao)

def exibir_extrato(clientes: Dict[str, PessoaFisica]):
    cpf = input("Informe o CPF do cliente: ")
    cliente = filtrar_cliente(cpf, clientes)
    if not cliente:
        mensagem("Cliente não encontrado!", "erro")
        return
    conta = recuperar_conta_cliente(cliente)
    if not conta:
        return
    print("\n================ EXTRATO ================")
    transacoes = conta.historico.transacoes
    if not transacoes:
        print("Não foram realizadas movimentações.")
    else:
        for transacao in transacoes:
            print(f"{transacao['tipo']}:\tR$ {transacao['valor']:.2f} em {transacao['data']}")
    print(f"\nSaldo:\tR$ {conta.saldo:.2f}")
    print("==========================================")

def criar_cliente(clientes: Dict[str, PessoaFisica]):
    cpf = input("Informe o CPF (somente número): ")
    cpf = normalizar_cpf(cpf)
    if not validar_cpf(cpf):
        mensagem("CPF inválido! Deve conter 11 dígitos numéricos.", "erro")
        return
    if cpf in clientes:
        mensagem("Já existe cliente com esse CPF!", "erro")
        return
    nome = input("Informe o nome completo: ")
    data_nascimento = input("Informe a data de nascimento (dd-mm-aaaa): ")
    try:
        datetime.strptime(data_nascimento, "%d-%m-%Y")
    except ValueError:
        mensagem("Data de nascimento inválida! Use o formato dd-mm-aaaa.", "erro")
        return
    endereco = input("Informe o endereço (logradouro, nro - bairro - cidade/sigla estado): ")
    cliente = PessoaFisica(nome=nome, data_nascimento=data_nascimento, cpf=cpf, endereco=endereco)
    clientes[cpf] = cliente
    mensagem("Cliente criado com sucesso!", "sucesso")

def criar_conta(numero_conta: int, clientes: Dict[str, PessoaFisica], contas: Dict[int, ContaCorrente]):
    cpf = input("Informe o CPF do cliente: ")
    cliente = filtrar_cliente(cpf, clientes)
    if not cliente:
        mensagem("Cliente não encontrado, fluxo de criação de conta encerrado!", "erro")
        return
    conta = ContaCorrente.nova_conta(cliente=cliente, numero=numero_conta)
    contas[numero_conta] = conta
    cliente.adicionar_conta(conta)
    mensagem("Conta criada com sucesso!", "sucesso")

def listar_contas(contas: Dict[int, ContaCorrente]):
    if not contas:
        mensagem("Nenhuma conta cadastrada.", "info")
        return
    for conta in contas.values():
        print("=" * 100)
        print(textwrap.dedent(str(conta)))

def main():
    """Função principal do sistema bancário."""
    clientes: Dict[str, PessoaFisica] = {}
    contas: Dict[int, ContaCorrente] = {}
    while True:
        try:
            opcao = menu()
        except (EOFError, KeyboardInterrupt):
            mensagem("Saindo do sistema...", "info")
            break
        if opcao == "d":
            depositar(clientes)
        elif opcao == "s":
            sacar(clientes)
        elif opcao == "e":
            exibir_extrato(clientes)
        elif opcao == "nu":
            criar_cliente(clientes)
        elif opcao == "nc":
            numero_conta = len(contas) + 1
            criar_conta(numero_conta, clientes, contas)
        elif opcao == "lc":
            listar_contas(contas)
        elif opcao == "q":
            mensagem("Saindo do sistema...", "info")
            break
        else:
            mensagem("Operação inválida, por favor selecione novamente.", "erro")
if __name__ == "__main__":
    main()