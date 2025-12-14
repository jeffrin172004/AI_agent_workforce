import React from 'react';
import ReactMarkdown from 'react-markdown';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { materialDark } from 'react-syntax-highlighter/dist/cjs/styles/prism'; 

/**
 * Renders AI-generated content (code, reports, docs) which is expected to be in Markdown format.
 * Includes support for syntax highlighting code blocks.
 */
const ArtifactRenderer = ({ content }) => {
    // Custom renderers object for ReactMarkdown
    const components = {
        code({ node, inline, className, children, ...props }) {
            const match = /language-(\w+)/.exec(className || '');
            
            // Check if it's a code block (not inline) and if a language is specified
            return !inline && match ? (
                <SyntaxHighlighter
                    style={materialDark} // Applies a dark theme to the code block
                    language={match[1]}  // Uses the language specified in the markdown (e.g., ```python)
                    PreTag="div"
                    {...props}
                >
                    {String(children).replace(/\n$/, '')}
                </SyntaxHighlighter>
            ) : (
                // Fallback for inline code (e.g., `variable`)
                <code className={className} {...props}>
                    {children}
                </code>
            );
        },
    };

    return (
        <div className="artifact-content">
            <ReactMarkdown components={components}>
                {content}
            </ReactMarkdown>
        </div>
    );
};

export default ArtifactRenderer;