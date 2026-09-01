class ProductNotFoundError(ValueError):
    """Quando tenta vender um produto inexistente"""

class InsufficientStockError(ValueError):
    """Tenta vender mais doque a quantidade do estoque"""

class SaleNotFoundError(ValueError):
    """Quando uma venda não é encontrada"""

class SaleAlreadyCancelledError(ValueError):
    """Quando uma venda cancelada recebe outro cancelamento"""
