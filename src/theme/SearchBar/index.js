import React, { useCallback, useEffect, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import clsx from 'clsx';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import useIsBrowser from '@docusaurus/useIsBrowser';
import { useHistory, useLocation } from '@docusaurus/router';
// Search index, worker and result helpers from @easyops-cn/docusaurus-search-local.
// Only the UI is replaced: an inline autocomplete becomes a button plus a modal.
import {
  fetchIndexesByWorker,
  searchByWorker,
} from '@easyops-cn/docusaurus-search-local/dist/client/client/theme/searchByWorker';
import { SearchDocumentType } from '@easyops-cn/docusaurus-search-local/dist/client/shared/interfaces';
import { highlight } from '@easyops-cn/docusaurus-search-local/dist/client/client/utils/highlight';
import { highlightStemmed } from '@easyops-cn/docusaurus-search-local/dist/client/client/utils/highlightStemmed';
import { getStemmedPositions } from '@easyops-cn/docusaurus-search-local/dist/client/client/utils/getStemmedPositions';
import { concatDocumentPath } from '@easyops-cn/docusaurus-search-local/dist/client/client/utils/concatDocumentPath';
import {
  parseKeymap,
  matchesKeymap,
  getKeymapHints,
} from '@easyops-cn/docusaurus-search-local/dist/client/client/utils/keymap';
import { isMacPlatform } from '@easyops-cn/docusaurus-search-local/dist/client/client/utils/platform';
import {
  Mark,
  searchBarShortcutKeymap,
} from '@easyops-cn/docusaurus-search-local/dist/client/client/utils/proxiedGenerated';
import styles from './styles.module.css';

const RESULT_LIMIT = 20;
const HIGHLIGHT_PARAM = '_highlight';

function resultUrl({ document: { u, h }, tokens }) {
  let url = u;
  if (Mark && tokens.length > 0) {
    const params = new URLSearchParams();
    tokens.forEach((t) => params.append(HIGHLIGHT_PARAM, t));
    url += `?${params}`;
  }
  return h ? url + h : url;
}

// Title and breadcrumb as HTML strings; the plugin helpers escape the content.
function resultHtml({ document, type, page, metadata, tokens }) {
  const title =
    type === SearchDocumentType.Keywords
      ? highlight(document.s, tokens)
      : highlightStemmed(document.t, getStemmedPositions(metadata, 't'), tokens);
  const path = page
    ? (page.b ?? []).concat(page.t).concat(!document.s || document.s === page.t ? [] : document.s)
    : document.b ?? [];
  return { title, path: concatDocumentPath(path) };
}

function ResultIcon({ type }) {
  if (type === SearchDocumentType.Heading) {
    return <span className={styles.hash} aria-hidden="true">#</span>;
  }
  const page = type === SearchDocumentType.Title || type === SearchDocumentType.Keywords;
  return (
    <svg className={styles.icon} viewBox="0 0 20 20" aria-hidden="true">
      {page ? (
        <path d="M16 6v11c0 .5-.3 1-1 1H5c-.6 0-1-.4-1-1V3c0-.6.4-1 1-1h7l4 4zM12 2v4h4" />
      ) : (
        <path d="M16 5H4m12 5H4m12 5H4" />
      )}
    </svg>
  );
}

// Highlight search terms on the page opened from a result (?_highlight=...).
function useHighlightOnTargetPage() {
  const isBrowser = useIsBrowser();
  const location = useLocation();
  useEffect(() => {
    if (!Mark || !isBrowser) return;
    const keywords = new URLSearchParams(location.search).getAll(HIGHLIGHT_PARAM);
    // Run after code blocks re-render, or their marks are lost.
    const id = setTimeout(() => {
      const root = document.querySelector('article');
      if (!root) return;
      const mark = new Mark(root);
      mark.unmark();
      if (keywords.length) {
        mark.mark(keywords, { exclude: ['.theme-doc-toc-mobile > button'] });
      }
    });
    return () => clearTimeout(id);
  }, [isBrowser, location.search, location.pathname]);
}

function SearchModal({ baseUrl, onClose }) {
  const history = useHistory();
  const inputRef = useRef(null);
  const listRef = useRef(null);
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [selected, setSelected] = useState(0);
  const [indexReady, setIndexReady] = useState(false);

  useEffect(() => {
    let live = true;
    fetchIndexesByWorker(baseUrl, '').then(() => live && setIndexReady(true));
    return () => {
      live = false;
    };
  }, [baseUrl]);

  useEffect(() => {
    if (!query.trim() || !indexReady) {
      setResults([]);
      return undefined;
    }
    let live = true;
    searchByWorker(baseUrl, '', query, RESULT_LIMIT).then((r) => {
      if (!live) return;
      setResults(r);
      setSelected(0);
    });
    return () => {
      live = false;
    };
  }, [query, indexReady, baseUrl]);

  useEffect(() => {
    const prevOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    inputRef.current?.focus();
    return () => {
      document.body.style.overflow = prevOverflow;
    };
  }, []);

  useEffect(() => {
    listRef.current
      ?.querySelector(`[data-index="${selected}"]`)
      ?.scrollIntoView({ block: 'nearest' });
  }, [selected]);

  const open = useCallback(
    (result) => {
      onClose();
      history.push(resultUrl(result));
    },
    [history, onClose],
  );

  const onKeyDown = (e) => {
    if (e.key === 'Escape') {
      e.preventDefault();
      onClose();
    } else if (e.key === 'ArrowDown' && results.length) {
      e.preventDefault();
      setSelected((i) => (i + 1) % results.length);
    } else if (e.key === 'ArrowUp' && results.length) {
      e.preventDefault();
      setSelected((i) => (i - 1 + results.length) % results.length);
    } else if (e.key === 'Enter' && results[selected]) {
      e.preventDefault();
      open(results[selected]);
    } else if (e.key === 'Tab') {
      // Arrow keys move through results; keep focus inside the dialog.
      e.preventDefault();
    }
  };

  const seeAllUrl = `${baseUrl}search/?${new URLSearchParams({ q: query })}`;
  let status = null;
  if (!query.trim()) status = 'Type to search the documentation.';
  else if (!indexReady) status = 'Loading search index...';
  else if (!results.length) status = `No results for "${query}".`;

  return (
    <div className={styles.backdrop} onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div
        className={styles.modal}
        role="dialog"
        aria-modal="true"
        aria-label="Search documentation"
        onKeyDown={onKeyDown}>
        <div className={styles.inputRow}>
          <svg className={styles.inputIcon} viewBox="0 0 24 24" aria-hidden="true">
            <circle cx="11" cy="11" r="7" />
            <path d="M21 21l-4.35-4.35" />
          </svg>
          <input
            ref={inputRef}
            className={styles.input}
            type="search"
            placeholder="Search documentation..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            role="combobox"
            aria-expanded={results.length > 0}
            aria-controls="search-modal-results"
            aria-activedescendant={results.length ? `search-modal-result-${selected}` : undefined}
            autoComplete="off"
            spellCheck={false}
          />
          <button type="button" className={styles.esc} onClick={onClose} aria-label="Close search">
            Esc
          </button>
        </div>

        <div className={styles.body} ref={listRef}>
          {status ? (
            <p className={styles.status}>{status}</p>
          ) : (
            <ul id="search-modal-results" className={styles.results} role="listbox">
              {results.map((r, i) => {
                const { title, path } = resultHtml(r);
                return (
                  <li key={`${r.document.i}-${i}`} role="presentation">
                    <a
                      id={`search-modal-result-${i}`}
                      data-index={i}
                      role="option"
                      aria-selected={i === selected}
                      tabIndex={-1}
                      href={resultUrl(r)}
                      className={clsx(styles.result, i === selected && styles.resultActive)}
                      onMouseMove={() => i !== selected && setSelected(i)}
                      onClick={(e) => {
                        if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
                        e.preventDefault();
                        open(r);
                      }}>
                      <ResultIcon type={r.type} />
                      <span className={styles.resultText}>
                        <span className={styles.resultTitle} dangerouslySetInnerHTML={{ __html: title }} />
                        {path && (
                          <span className={styles.resultPath} dangerouslySetInnerHTML={{ __html: path }} />
                        )}
                      </span>
                      <span className={styles.enter} aria-hidden="true">↵</span>
                    </a>
                  </li>
                );
              })}
            </ul>
          )}
        </div>

        <div className={styles.footer}>
          <span className={styles.keys}>
            <kbd>↑</kbd>
            <kbd>↓</kbd> to navigate <kbd>↵</kbd> to open <kbd>Esc</kbd> to close
          </span>
          {query.trim() && (
            <a
              className={styles.seeAll}
              href={seeAllUrl}
              onClick={(e) => {
                if (e.metaKey || e.ctrlKey) return;
                e.preventDefault();
                onClose();
                history.push(seeAllUrl);
              }}>
              See all results
            </a>
          )}
        </div>
      </div>
    </div>
  );
}

export default function SearchBar() {
  const isBrowser = useIsBrowser();
  const {
    siteConfig: { baseUrl },
  } = useDocusaurusContext();
  const [open, setOpen] = useState(false);
  const buttonRef = useRef(null);

  useHighlightOnTargetPage();

  const close = useCallback(() => {
    setOpen(false);
    buttonRef.current?.focus();
  }, []);

  useEffect(() => {
    if (!searchBarShortcutKeymap) return undefined;
    const keymap = parseKeymap(searchBarShortcutKeymap);
    const onKey = (e) => {
      if (matchesKeymap(e, keymap)) {
        e.preventDefault();
        setOpen((o) => !o);
      }
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, []);

  const hints =
    isBrowser && searchBarShortcutKeymap
      ? getKeymapHints(searchBarShortcutKeymap, isMacPlatform())
      : [];

  return (
    <div className={clsx('navbar__search', styles.searchBox)}>
      <button
        ref={buttonRef}
        type="button"
        className={styles.trigger}
        onClick={() => setOpen(true)}
        onMouseEnter={() => fetchIndexesByWorker(baseUrl, '')}
        aria-haspopup="dialog"
        aria-label="Search documentation">
        <svg className={styles.triggerIcon} viewBox="0 0 24 24" aria-hidden="true">
          <circle cx="11" cy="11" r="7" />
          <path d="M21 21l-4.35-4.35" />
        </svg>
        <span className={styles.triggerLabel}>Search...</span>
        {hints.length > 0 && (
          <span className={styles.triggerKeys} aria-hidden="true">
            {hints.map((h) => (
              <kbd key={h}>{h}</kbd>
            ))}
          </span>
        )}
      </button>
      {open && createPortal(<SearchModal baseUrl={baseUrl} onClose={close} />, document.body)}
    </div>
  );
}
