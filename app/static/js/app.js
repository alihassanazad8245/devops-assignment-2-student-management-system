// Delete confirmation dialog and dismissible flash messages.
(function () {
  var dialog = document.getElementById("delete-dialog");
  if (dialog) {
    var form = document.getElementById("delete-form");
    var nameBox = document.getElementById("delete-name");
    document.querySelectorAll(".js-delete").forEach(function (button) {
      button.addEventListener("click", function () {
        form.action = button.dataset.action;
        nameBox.textContent = button.dataset.name;
        dialog.showModal();
      });
    });
    document.getElementById("delete-cancel").addEventListener("click", function () {
      dialog.close();
    });
  }
  document.querySelectorAll(".flash-close").forEach(function (button) {
    button.addEventListener("click", function () {
      button.parentElement.remove();
    });
  });
})();
