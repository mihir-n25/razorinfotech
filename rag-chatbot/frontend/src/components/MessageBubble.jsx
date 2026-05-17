import React from "react";
import ReactMarkdown from "react-markdown";
import "./MessageBubble.css";

export default function MessageBubble({ role, text }) {
  const isUser = role === "user";
  return (
    <div className={`bubble-row ${isUser ? "bubble-row--user" : "bubble-row--assistant"}`}>
      {!isUser && <div className="avatar avatar--assistant">AI</div>}
      <div className={`bubble ${isUser ? "bubble--user" : "bubble--assistant"}`}>
        {isUser ? text : (
          <div className="markdown-body">
            <ReactMarkdown>{text}</ReactMarkdown>
          </div>
        )}
      </div>
      {isUser && <div className="avatar avatar--user">You</div>}
    </div>
  );
}
