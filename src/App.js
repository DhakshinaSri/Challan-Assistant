import React, { useState } from "react";
import axios from "axios";
import "./styles.css";
import "./i18n";
import { useTranslation } from "react-i18next";

function App() {
  // 👇 Start at the language page
  const [currentPage, setCurrentPage] = useState("language");
  const [challanType, setChallanType] = useState("Deposit");
  const [file, setFile] = useState(null);
  const [formData, setFormData] = useState(null);

  const { t, i18n } = useTranslation();

  const changeLanguage = (lng) => {
    i18n.changeLanguage(lng);
    // after selecting language, go to challan selection
    setCurrentPage("select");
  };

  const handleChallanSelect = (type) => {
    setChallanType(type);
    setCurrentPage("form");
  };

  const handleUpload = async () => {
    const data = new FormData();
    data.append("challan_type", challanType);
    data.append("file", file);

    const res = await axios.post("http://localhost:8000/upload-challan/", data);
    setFormData(res.data);
  };

  // --- Page 1 : Language Selection  --------------------------------------
  if (currentPage === "language") {
    return (
      <div className="card">
        <h2>Select Language</h2>
        <button className="btn" onClick={() => changeLanguage("en")}>English</button>
        <button className="btn" onClick={() => changeLanguage("ta")}>தமிழ்</button>
        <button className="btn" onClick={() => changeLanguage("hi")}>हिंदी</button>
      </div>
    );
  }

  // --- Page 2 : Select Challan -------------------------------------------
  if (currentPage === "select") {
    return (
      <div className="card">
        <h2>{t("choose_challan")}</h2>
        <button className="btn" onClick={() => handleChallanSelect("Deposit")}>
          {t("deposit")}
        </button>
        <button className="btn" onClick={() => handleChallanSelect("Withdrawal")}>
          {t("withdrawal")}
        </button>
        <button className="btn" onClick={() => handleChallanSelect("Fee Payment")}>
          {t("fee_payment")}
        </button>
      </div>
    );
  }

  // --- Page 3 : Form ------------------------------------------------------
  return (
    <div className="card">
      <h2>{t("form_title", { type: challanType })}</h2>

      {!formData ? (
        <>
          <input
            type="file"
            className="input-field"
            onChange={(e) => setFile(e.target.files[0])}
          />
          <button className="btn" onClick={handleUpload}>
            {t("upload_extract")}
          </button>
        </>
      ) : (
        <>
          {Object.keys(formData).map((field) => (
            <div key={field} className="input-wrapper">
              <label className="input-label">{field}</label>
              <input
                className="input-field"
                value={formData[field]}
                onChange={(e) =>
                  setFormData({ ...formData, [field]: e.target.value })
                }
              />
            </div>
          ))}
          <div className="actions">
            <button
              className="btn"
              onClick={() => {
                setFormData(null);
                setCurrentPage("select");
              }}
            >
              {t("reset")}
            </button>
            <button className="btn">{t("preview")}</button>
          </div>
        </>
      )}
    </div>
  );
}

export default App;
