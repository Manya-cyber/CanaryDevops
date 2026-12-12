
import { useState } from "react";
import "./App.css";

function App() {
  const [form, setForm] = useState({
    studentName: "",
    subject: "",
    message: "",
    rating: 5,
  });

  const [feedbackList, setFeedbackList] = useState([]);
  const [editingId, setEditingId] = useState(null);

  function handleChange(e) {
    const { name, value } = e.target;

    setForm({
      ...form,
      [name]: name === "rating" ? Number(value) : value,
    });
  }

  function handleSubmit(e) {
    e.preventDefault();

    if (editingId) {
      setFeedbackList(
        feedbackList.map((item) =>
          item.feedbackId === editingId ? { ...form, feedbackId: editingId } : item
        )
      );
      setEditingId(null);
    } else {
      const newFeedback = {
        ...form,
        feedbackId: Date.now().toString(),
      };

      setFeedbackList([newFeedback, ...feedbackList]);
    }

    setForm({
      studentName: "",
      subject: "",
      message: "",
      rating: 5,
    });
  }

  function handleEdit(feedback) {
    setForm({
      studentName: feedback.studentName,
      subject: feedback.subject,
      message: feedback.message,
      rating: feedback.rating,
    });

    setEditingId(feedback.feedbackId);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function handleDelete(id) {
    setFeedbackList(
      feedbackList.filter((item) => item.feedbackId !== id)
    );

    if (editingId === id) {
      cancelEdit();
    }
  }

  function cancelEdit() {
    setEditingId(null);
    setForm({
      studentName: "",
      subject: "",
      message: "",
      rating: 5,
    });
  }

  return (
    <div className="app">
      <header className="navbar">
        <div className="brand">
          <div className="brand-icon">F</div>
          <span>Feedback<span className="brand-highlight">Hub</span></span>
        </div>
        <div className="nav-tag">STUDENT PORTAL</div>
      </header>

      <main className="main-container">
        <section className="hero">
          <div>
            <span className="eyebrow">YOUR VOICE MATTERS</span>
            <h1>Share your thoughts.<br /><span>Make a difference.</span></h1>
            <p>
              Help us improve your learning experience.
              Your feedback helps make every class better.
            </p>
          </div>

          <div className="hero-decoration">
            <div className="hero-circle">✦</div>
            <span>We value your feedback</span>
          </div>
        </section>

        <section className="content-grid">
          <div className="form-panel">
            <div className="section-heading">
              <div>
                <span className="eyebrow">FEEDBACK FORM</span>
                <h2>{editingId ? "Update feedback" : "Tell us what you think"}</h2>
              </div>
              <div className="heading-icon">✎</div>
            </div>

            <form onSubmit={handleSubmit}>
              <div className="field">
                <label>Student name</label>
                <input
                  name="studentName"
                  placeholder="Enter your full name"
                  value={form.studentName}
                  onChange={handleChange}
                  required
                />
              </div>

              <div className="field">
                <label>Subject</label>
                <input
                  name="subject"
                  placeholder="e.g. Cloud Computing"
                  value={form.subject}
                  onChange={handleChange}
                  required
                />
              </div>

              <div className="field">
                <label>Your feedback</label>
                <textarea
                  name="message"
                  placeholder="Tell us about your learning experience..."
                  value={form.message}
                  onChange={handleChange}
                  required
                />
              </div>

              <div className="field">
                <label>Rate your experience</label>
                <select
                  name="rating"
                  value={form.rating}
                  onChange={handleChange}
                >
                  {[5, 4, 3, 2, 1].map((number) => (
                    <option key={number} value={number}>
                      {number} out of 5
                    </option>
                  ))}
                </select>
              </div>

              <button className="submit-btn" type="submit">
                {editingId ? "Save Changes" : "Submit Feedback"}
                <span>→</span>
              </button>

              {editingId && (
                <button
                  className="cancel-btn"
                  type="button"
                  onClick={cancelEdit}
                >
                  Cancel editing
                </button>
              )}
            </form>

            <p className="privacy-note">
              <span>✓</span> Your feedback helps improve the learning experience.
            </p>
          </div>

          <div className="feedback-panel">
            <div className="section-heading">
              <div>
                <span className="eyebrow">COMMUNITY VOICES</span>
                <h2>Recent feedback</h2>
              </div>
              <div className="count-badge">{feedbackList.length}</div>
            </div>

            {feedbackList.length === 0 ? (
              <div className="empty-state">
                <div className="empty-icon">✧</div>
                <h3>No feedback yet</h3>
                <p>Be the first to share your experience!</p>
              </div>
            ) : (
              <div className="feedback-list">
                {feedbackList.map((feedback) => (
                  <article className="feedback-card" key={feedback.feedbackId}>
                    <div className="card-top">
                      <div className="avatar">
                        {feedback.studentName.charAt(0).toUpperCase()}
                      </div>

                      <div className="student-info">
                        <h3>{feedback.studentName}</h3>
                        <span>{feedback.subject}</span>
                      </div>

                      <div className="rating">
                        {"★".repeat(feedback.rating)}
                        {"☆".repeat(5 - feedback.rating)}
                      </div>
                    </div>

                    <p className="feedback-message">{feedback.message}</p>

                    <div className="card-actions">
                      <button
                        type="button"
                        className="edit-btn"
                        onClick={() => handleEdit(feedback)}
                      >
                        Edit
                      </button>

                      <button
                        type="button"
                        className="delete-btn"
                        onClick={() => handleDelete(feedback.feedbackId)}
                      >
                        Delete
                      </button>
                    </div>
                  </article>
                ))}
              </div>
            )}
          </div>
        </section>

        <footer>
          <p>FeedbackHub © 2026 · Built for a better learning experience.</p>
        </footer>
      </main>
    </div>
  );
}

export default App;
