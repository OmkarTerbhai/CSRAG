from app.rag.decision_gateway import DecisionGateway;

class SragNodes :
    """SRAG Nodes, viz:-
    retrieval gate, support gate, is answer in docs, is ans correct"""

    def __init__(
            self,
            decisions: DecisionGateway
    ):