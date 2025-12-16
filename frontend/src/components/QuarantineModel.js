// src/QuarantineModal.js
import React from "react";
import "./QuarantineModal.css";
import QuarantineModal from "./components/QuarantineModal";


function QuarantineModal({ file, onClose }) {
  if (!file) return null;

  return (
    <div className="modal-overlay">
      <div className="modal">
        <h2>Quarantined File Details</h2>

        <div className="modal-content">
          <p><strong>File Name:</strong> {file.file_name}</p>
          <p><strong>Original Path:</strong> {file.file_path}</p>
          <p><strong>Quarantine Path:</strong> {file.quarantine_path}</p>
          <p><strong>Entropy:</strong> {file.entropy}</p>
          <p><strong>AI Score:</strong> {file.ml_score}</p>
        </div>

        <button className="modal-btn" onClick={onClose}>Close</button>
      </div>
    </div>
  );
}

export default QuarantineModal;
