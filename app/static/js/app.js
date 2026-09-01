function normalizeDecimalInput(value, fieldName) {
    const decimalPattern = /^\d+(?:[.,]\d{1,2})?$/;
    const trimmedValue = value.trim();

    if (!decimalPattern.test(trimmedValue)) {
        throw new Error(
            `${fieldName}: use até duas casas decimais, `
            + "com vírgula ou ponto e sem separador de milhar.",
        );
    }

    return trimmedValue.replace(",", ".");
}

function initializeStockPage() {
    const dialog = document.querySelector("#product-dialog");

    if (!dialog) {
        return;
    }

    const form = document.querySelector("#product-form");
    const dialogTitle = document.querySelector("#product-dialog-title");
    const productId = document.querySelector("#product-id");
    const productName = document.querySelector("#product-name");
    const productQuantity = document.querySelector("#product-quantity");
    const productCost = document.querySelector("#product-cost");
    const productMargin = document.querySelector("#product-margin");
    const formError = document.querySelector("#form-error");
    const saveButton = document.querySelector("#save-product");
    const feedback = document.querySelector("#stock-feedback");
    const feedbackStorageKey = "zyxonimp-stock-feedback";

    function showFeedback(message, type = "success") {
        feedback.textContent = message;
        feedback.classList.remove("feedback-success", "feedback-error");
        feedback.classList.add(
            type === "error" ? "feedback-error" : "feedback-success",
        );

        window.setTimeout(() => {
            feedback.textContent = "";
            feedback.classList.remove("feedback-success", "feedback-error");
        }, 5000);
    }

    function storeFeedback(message) {
        window.sessionStorage.setItem(feedbackStorageKey, message);
    }

    function restoreFeedback() {
        const message = window.sessionStorage.getItem(feedbackStorageKey);

        if (!message) {
            return;
        }

        window.sessionStorage.removeItem(feedbackStorageKey);
        showFeedback(message);
    }

    function showDialog() {
        if (typeof dialog.showModal === "function") {
            dialog.showModal();
        } else {
            dialog.setAttribute("open", "");
        }
    }

    function closeDialog() {
        if (typeof dialog.close === "function") {
            dialog.close();
        } else {
            dialog.removeAttribute("open");
        }
    }

    function openCreateDialog() {
        form.reset();
        productId.value = "";
        productQuantity.value = "0";
        productMargin.value = "30";
        formError.textContent = "";
        dialogTitle.textContent = "Adicionar produto";
        saveButton.textContent = "Salvar produto";
        showDialog();
        productName.focus();
    }

    function openEditDialog(button) {
        form.reset();
        productId.value = button.dataset.id;
        productName.value = button.dataset.name;
        productQuantity.value = button.dataset.quantity;
        productCost.value = button.dataset.cost;
        productMargin.value = button.dataset.margin;
        formError.textContent = "";
        dialogTitle.textContent = "Editar produto";
        saveButton.textContent = "Salvar alterações";
        showDialog();
        productName.focus();
    }

    async function getErrorMessage(response) {
        const data = await response.json().catch(() => null);

        if (Array.isArray(data?.detail)) {
            return data.detail.map((error) => error.msg).join("; ");
        }

        return data?.detail ?? "Não foi possível concluir a operação.";
    }

    restoreFeedback();

    document.querySelectorAll(".open-product-dialog").forEach((button) => {
        button.addEventListener("click", openCreateDialog);
    });

    document.querySelectorAll(".edit-product").forEach((button) => {
        button.addEventListener("click", () => openEditDialog(button));
    });

    document.querySelector("#close-product-dialog").addEventListener(
        "click",
        closeDialog,
    );

    document.querySelector("#cancel-product-form").addEventListener(
        "click",
        closeDialog,
    );

    form.addEventListener("submit", async (event) => {
        event.preventDefault();
        formError.textContent = "";
        saveButton.disabled = true;

        try {
            const id = productId.value;
            const payload = {
                name: productName.value.trim(),
                quantity: Number(productQuantity.value),
                unit_cost_brl: normalizeDecimalInput(
                    productCost.value,
                    "Custo unitário",
                ),
                margin_percent: productMargin.value,
            };

            const url = id ? `/products/${id}` : "/products";
            const method = id ? "PUT" : "POST";
            const response = await fetch(url, {
                method,
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify(payload),
            });

            if (!response.ok) {
                throw new Error(await getErrorMessage(response));
            }

            storeFeedback(
                id
                    ? "Produto atualizado com sucesso."
                    : "Produto adicionado com sucesso.",
            );
            window.location.reload();
        } catch (error) {
            formError.textContent = error.message;
            saveButton.disabled = false;
        }
    });

    document.querySelectorAll(".delete-product").forEach((button) => {
        button.addEventListener("click", async () => {
            const confirmed = window.confirm(
                `Deseja excluir o produto "${button.dataset.name}"?`,
            );

            if (!confirmed) {
                return;
            }

            button.disabled = true;

            try {
                const response = await fetch(`/products/${button.dataset.id}`, {
                    method: "DELETE",
                });

                if (!response.ok) {
                    throw new Error(await getErrorMessage(response));
                }

                storeFeedback("Produto excluído com sucesso.");
                window.location.reload();
            } catch (error) {
                showFeedback(error.message, "error");
                button.disabled = false;
            }
        });
    });
}

async function getApiErrorMessage(response) {
    const data = await response.json().catch(() => null);

    if (Array.isArray(data?.detail)) {
        return data.detail.map((error) => error.msg).join("; ");
    }

    return data?.detail ?? "Não foi possível concluir a operação.";
}

function initializeCalculatorPage() {
    const form = document.querySelector("#calculator-form");

    if (!form) {
        return;
    }

    const productCurrencyInput = document.querySelector("#product-currency");
    const productAmountInput = document.querySelector("#product-amount");
    const freightCurrencyInput = document.querySelector("#freight-currency");
    const freightAmountInput = document.querySelector("#freight-amount");
    const taxesInput = document.querySelector("#taxes-brl");
    const otherCostsInput = document.querySelector("#other-costs-brl");
    const quantityInput = document.querySelector("#import-quantity");
    const marginInput = document.querySelector("#calculator-margin");
    const errorMessage = document.querySelector("#calculator-error");
    const submitButton = document.querySelector("#calculate-import");
    const resultPanel = document.querySelector("#calculator-result");
    const productOriginal = document.querySelector("#result-product-original");
    const productRate = document.querySelector("#result-product-rate");
    const productCost = document.querySelector("#result-product-cost");
    const freightOriginal = document.querySelector("#result-freight-original");
    const freightRate = document.querySelector("#result-freight-rate");
    const freightCost = document.querySelector("#result-freight-cost");
    const taxes = document.querySelector("#result-taxes");
    const otherCosts = document.querySelector("#result-other-costs");
    const totalCost = document.querySelector("#result-total-cost");
    const quantity = document.querySelector("#result-quantity");
    const unitCost = document.querySelector("#result-unit-cost");
    const salePrice = document.querySelector("#result-sale-price");
    const unitProfit = document.querySelector("#result-unit-profit");
    const projectedProfit = document.querySelector("#result-projected-profit");
    const appliedMargin = document.querySelector("#result-margin");
    const stockForm = document.querySelector("#save-to-stock-form");
    const stockProductName = document.querySelector("#stock-product-name");
    const stockSaveButton = document.querySelector("#save-to-stock");
    const stockSaveFeedback = document.querySelector("#stock-save-feedback");
    const savedProductLink = document.querySelector("#view-saved-product");
    let latestCalculation = null;

    const brlFormatter = new Intl.NumberFormat("pt-BR", {
        style: "currency",
        currency: "BRL",
    });
    const amountFormatter = new Intl.NumberFormat("pt-BR", {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2,
    });
    const rateFormatter = new Intl.NumberFormat("pt-BR", {
        minimumFractionDigits: 2,
        maximumFractionDigits: 6,
    });

    function formatBrl(value) {
        return brlFormatter.format(Number(value));
    }

    function formatAmount(value, currency) {
        return `${amountFormatter.format(Number(value))} ${currency}`;
    }

    form.addEventListener("submit", async (event) => {
        event.preventDefault();
        errorMessage.textContent = "";
        resultPanel.hidden = true;
        latestCalculation = null;
        stockSaveFeedback.textContent = "";
        stockSaveFeedback.classList.remove(
            "feedback-success",
            "feedback-error",
        );
        savedProductLink.hidden = true;
        stockSaveButton.disabled = false;
        stockSaveButton.textContent = "Salvar no estoque";
        submitButton.disabled = true;
        submitButton.textContent = "Calculando...";

        try {
            const payload = {
                product_currency: productCurrencyInput.value,
                product_amount: normalizeDecimalInput(
                    productAmountInput.value,
                    "Valor dos produtos",
                ),
                freight_currency: freightCurrencyInput.value,
                freight_amount: normalizeDecimalInput(
                    freightAmountInput.value,
                    "Valor do frete",
                ),
                taxes_brl: normalizeDecimalInput(
                    taxesInput.value,
                    "Impostos",
                ),
                other_costs_brl: normalizeDecimalInput(
                    otherCostsInput.value,
                    "Outros custos",
                ),
                quantity: Number(quantityInput.value),
                margin_percent: normalizeDecimalInput(
                    marginInput.value,
                    "Margem",
                ),
            };

            const response = await fetch("/imports/calculate", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify(payload),
            });

            if (!response.ok) {
                throw new Error(await getApiErrorMessage(response));
            }

            const result = await response.json();

            productOriginal.textContent = formatAmount(
                result.product_amount,
                result.product_currency,
            );
            productRate.textContent = (
                `1 ${result.product_currency} = `
                + `${rateFormatter.format(Number(result.product_exchange_rate))} BRL`
            );
            productCost.textContent = formatBrl(result.product_cost_brl);
            freightOriginal.textContent = formatAmount(
                result.freight_amount,
                result.freight_currency,
            );
            freightRate.textContent = result.freight_exchange_rate === null
                ? "Não necessária"
                : (
                    `1 ${result.freight_currency} = `
                    + `${rateFormatter.format(Number(result.freight_exchange_rate))} BRL`
                );
            freightCost.textContent = formatBrl(result.freight_cost_brl);
            taxes.textContent = formatBrl(result.taxes_brl);
            otherCosts.textContent = formatBrl(result.other_costs_brl);
            totalCost.textContent = formatBrl(result.total_import_cost_brl);
            quantity.textContent = `${result.quantity} unidade(s)`;
            unitCost.textContent = formatBrl(result.unit_cost_brl);
            salePrice.textContent = formatBrl(
                result.suggested_sale_price_brl,
            );
            unitProfit.textContent = formatBrl(
                result.expected_profit_per_unit_brl,
            );
            projectedProfit.textContent = formatBrl(
                result.projected_profit_brl,
            );
            appliedMargin.textContent = (
                `${amountFormatter.format(Number(result.margin_percent))}%`
            );

            latestCalculation = result;
            resultPanel.hidden = false;
            resultPanel.scrollIntoView({behavior: "smooth", block: "nearest"});
        } catch (error) {
            errorMessage.textContent = (
                error instanceof Error
                    ? error.message
                    : "Não foi possível realizar o cálculo."
            );
        } finally {
            submitButton.disabled = false;
            submitButton.textContent = "Calcular importação";
        }
    });

    stockForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        stockSaveFeedback.textContent = "";
        stockSaveFeedback.classList.remove(
            "feedback-success",
            "feedback-error",
        );

        if (!latestCalculation) {
            stockSaveFeedback.textContent = "Faça o cálculo antes de salvar.";
            stockSaveFeedback.classList.add("feedback-error");
            return;
        }

        stockSaveButton.disabled = true;
        stockSaveButton.textContent = "Salvando...";

        const productPayload = {
            name: stockProductName.value.trim(),
            quantity: latestCalculation.quantity,
            unit_cost_brl: latestCalculation.unit_cost_brl,
            margin_percent: latestCalculation.margin_percent,
        };

        try {
            const response = await fetch("/products", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify(productPayload),
            });

            if (!response.ok) {
                throw new Error(await getApiErrorMessage(response));
            }

            stockSaveFeedback.textContent = (
                `Produto "${productPayload.name}" salvo com sucesso.`
            );
            stockSaveFeedback.classList.add("feedback-success");
            savedProductLink.hidden = false;
            stockSaveButton.textContent = "Produto salvo";
        } catch (error) {
            stockSaveFeedback.textContent = (
                error instanceof Error
                    ? error.message
                    : "Não foi possível salvar o produto."
            );
            stockSaveFeedback.classList.add("feedback-error");
            stockSaveButton.disabled = false;
            stockSaveButton.textContent = "Salvar no estoque";
        }
    });
}

function initializeSalesPage() {
    const feedback = document.querySelector("#sales-feedback");

    if (!feedback) {
        return;
    }

    const feedbackStorageKey = "zyxonimp-sales-feedback";
    const saleForm = document.querySelector("#sale-form");
    const productInput = document.querySelector("#sale-product");
    const quantityInput = document.querySelector("#sale-quantity");
    const salePriceInput = document.querySelector("#sale-unit-price");
    const saleFormError = document.querySelector("#sale-form-error");
    const saveSaleButton = document.querySelector("#save-sale");
    const productInfo = document.querySelector("#selected-product-info");
    const availableStock = document.querySelector("#sale-available-stock");
    const productCost = document.querySelector("#sale-product-cost");
    const cancelDialog = document.querySelector("#cancel-sale-dialog");
    const cancelForm = document.querySelector("#cancel-sale-form");
    const cancelSaleId = document.querySelector("#cancel-sale-id");
    const cancelSaleProduct = document.querySelector("#cancel-sale-product");
    const cancellationReason = document.querySelector("#cancellation-reason");
    const cancelSaleError = document.querySelector("#cancel-sale-error");
    const confirmCancelButton = document.querySelector(
        "#confirm-cancel-sale",
    );

    const brlFormatter = new Intl.NumberFormat("pt-BR", {
        style: "currency",
        currency: "BRL",
    });

    function storeFeedback(message) {
        window.sessionStorage.setItem(feedbackStorageKey, message);
    }

    function restoreFeedback() {
        const message = window.sessionStorage.getItem(feedbackStorageKey);

        if (!message) {
            return;
        }

        window.sessionStorage.removeItem(feedbackStorageKey);
        feedback.textContent = message;
        feedback.classList.add("feedback-success");
    }

    function showCancelDialog() {
        if (typeof cancelDialog.showModal === "function") {
            cancelDialog.showModal();
        } else {
            cancelDialog.setAttribute("open", "");
        }
    }

    function closeCancelDialog() {
        if (typeof cancelDialog.close === "function") {
            cancelDialog.close();
        } else {
            cancelDialog.removeAttribute("open");
        }
    }

    restoreFeedback();

    if (saleForm) {
        productInput.addEventListener("change", () => {
            const option = productInput.selectedOptions[0];
            const stock = Number(option.dataset.stock);
            const cost = Number(option.dataset.cost);

            quantityInput.max = String(stock);
            quantityInput.value = "1";
            availableStock.textContent = `${stock} unidade(s)`;
            productCost.textContent = brlFormatter.format(cost);
            productInfo.hidden = false;
        });

        saleForm.addEventListener("submit", async (event) => {
            event.preventDefault();
            saleFormError.textContent = "";
            saveSaleButton.disabled = true;
            saveSaleButton.textContent = "Registrando...";

            try {
                const payload = {
                    product_id: Number(productInput.value),
                    quantity: Number(quantityInput.value),
                    unit_sale_price_brl: normalizeDecimalInput(
                        salePriceInput.value,
                        "Preço de venda",
                    ),
                };

                const response = await fetch("/sales", {
                    method: "POST",
                    headers: {"Content-Type": "application/json"},
                    body: JSON.stringify(payload),
                });

                if (!response.ok) {
                    throw new Error(await getApiErrorMessage(response));
                }

                storeFeedback("Venda registrada e estoque atualizado.");
                window.location.reload();
            } catch (error) {
                saleFormError.textContent = (
                    error instanceof Error
                        ? error.message
                        : "Não foi possível registrar a venda."
                );
                saveSaleButton.disabled = false;
                saveSaleButton.textContent = "Registrar venda";
            }
        });
    }

    document.querySelectorAll(".open-cancel-sale").forEach((button) => {
        button.addEventListener("click", () => {
            cancelForm.reset();
            cancelSaleId.value = button.dataset.id;
            cancelSaleProduct.textContent = button.dataset.product;
            cancelSaleError.textContent = "";
            confirmCancelButton.disabled = false;
            confirmCancelButton.textContent = "Confirmar cancelamento";
            showCancelDialog();
            cancellationReason.focus();
        });
    });

    document.querySelector("#close-cancel-sale-dialog").addEventListener(
        "click",
        closeCancelDialog,
    );
    document.querySelector("#dismiss-cancel-sale").addEventListener(
        "click",
        closeCancelDialog,
    );

    cancelForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        cancelSaleError.textContent = "";
        confirmCancelButton.disabled = true;
        confirmCancelButton.textContent = "Cancelando...";

        try {
            const response = await fetch(
                `/sales/${cancelSaleId.value}/cancel`,
                {
                    method: "POST",
                    headers: {"Content-Type": "application/json"},
                    body: JSON.stringify({
                        cancellation_reason: cancellationReason.value,
                    }),
                },
            );

            if (!response.ok) {
                throw new Error(await getApiErrorMessage(response));
            }

            storeFeedback("Venda cancelada e unidades devolvidas ao estoque.");
            window.location.reload();
        } catch (error) {
            cancelSaleError.textContent = (
                error instanceof Error
                    ? error.message
                    : "Não foi possível cancelar a venda."
            );
            confirmCancelButton.disabled = false;
            confirmCancelButton.textContent = "Confirmar cancelamento";
        }
    });
}

document.addEventListener("DOMContentLoaded", () => {
    initializeStockPage();
    initializeCalculatorPage();
    initializeSalesPage();
});
