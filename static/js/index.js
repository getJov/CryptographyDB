document.addEventListener("DOMContentLoaded", () => {
  const loginSection = document.querySelector(".login-section");
  const registerLink = document.querySelector(".register-link");
  const loginLink = document.querySelector(".login-link");
  const loginBox = document.querySelector(".form-box.login");
  const registerBox = document.querySelector(".form-box.register");

  if (loginSection && registerLink && loginLink && loginBox && registerBox) {
    registerLink.addEventListener("click", (event) => {
      event.preventDefault();
      loginSection.classList.add("active");
      loginBox.setAttribute("aria-hidden", "true");
      registerBox.setAttribute("aria-hidden", "false");
    });

    loginLink.addEventListener("click", (event) => {
      event.preventDefault();
      loginSection.classList.remove("active");
      loginBox.setAttribute("aria-hidden", "false");
      registerBox.setAttribute("aria-hidden", "true");
    });
  }

  document.querySelectorAll(".toggle-password").forEach((button) => {
    button.addEventListener("click", () => {
      const targetId = button.getAttribute("data-target");
      const passwordField = document.getElementById(targetId);

      if (!passwordField) {
        return;
      }

      const isPassword = passwordField.type === "password";
      passwordField.type = isPassword ? "text" : "password";
      button.setAttribute("aria-label", isPassword ? "Hide password" : "Show password");
      button.innerHTML = isPassword
        ? "<i class='bx bxs-hide' aria-hidden='true'></i>"
        : "<i class='bx bxs-show' aria-hidden='true'></i>";
    });
  });

  const passwordInput = document.getElementById("register-password");
  const confirmPasswordInput = document.getElementById("confirm-password");
  const passwordStrengthMessage = document.getElementById("password-strength");
  const confirmMessage = document.getElementById("confirm-message");

  if (!passwordInput || !confirmPasswordInput || !passwordStrengthMessage || !confirmMessage) {
    return;
  }

  const setInputState = (input, state) => {
    const wrapper = input.closest(".input-box");
    if (!wrapper) {
      return;
    }
    wrapper.classList.remove("state-weak", "state-medium", "state-strong");
    wrapper.classList.add(`state-${state}`);
  };

  const checkPasswordStrength = (password) => {
    const lengthCriteria = password.length >= 12;
    const lowercaseCriteria = /[a-z]/.test(password);
    const uppercaseCriteria = /[A-Z]/.test(password);
    const numberCriteria = /\d/.test(password);
    const symbolCriteria = /\W/.test(password);

    if (
      lengthCriteria &&
      lowercaseCriteria &&
      uppercaseCriteria &&
      numberCriteria &&
      symbolCriteria
    ) {
      return "strong";
    }

    if (lengthCriteria && [lowercaseCriteria, uppercaseCriteria, numberCriteria, symbolCriteria].filter(Boolean).length >= 3) {
      return "medium";
    }

    return "weak";
  };

  passwordInput.addEventListener("input", () => {
    const strength = checkPasswordStrength(passwordInput.value);
    passwordStrengthMessage.textContent = strength.charAt(0).toUpperCase() + strength.slice(1);
    passwordStrengthMessage.className = `strength-message ${strength}`;
    setInputState(passwordInput, strength);
  });

  confirmPasswordInput.addEventListener("input", () => {
    const isMatch = confirmPasswordInput.value === passwordInput.value;
    confirmMessage.textContent = isMatch ? "Passwords match" : "Passwords do not match";
    confirmMessage.className = `confirm-message ${isMatch ? "strong" : "weak"}`;
    setInputState(confirmPasswordInput, isMatch ? "strong" : "weak");
  });
});
