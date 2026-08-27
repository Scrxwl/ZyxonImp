document.addEventListener("DOMContentLoaded", () => {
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

        const id = productId.value;
        const payload = {
            name: productName.value.trim(),
            quantity: Number(productQuantity.value),
            unit_cost_brl: productCost.value,
            margin_percent: productMargin.value,
        };

        const url = id ? `/products/${id}` : "/products";
        const method = id ? "PUT" : "POST";

        try {
            const response = await fetch(url, {
                method,
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify(payload),
            });

            if (!response.ok) {
                throw new Error(await getErrorMessage(response));
            }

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

                window.location.reload();
            } catch (error) {
                window.alert(error.message);
                button.disabled = false;
            }
        });
    });
});
