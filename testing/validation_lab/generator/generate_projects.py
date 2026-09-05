"""IMPRINT-1 Validation Lab: Synthetic Project Generator.

Generates reproducible multi-language synthetic projects containing all 8
Tier-1 languages, metadata formats, exclusions, binaries, and unsupported files.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional


def create_clean_synthetic_project(
    target_dir: Path,
    project_name: str = "synthetic-polyglot",
    project_id: str = "IMPRINT-P-LAB000000001",
    author_id: str = "IMPRINT-R-DEV000000001",
) -> Path:
    """Generate a comprehensive multi-language project tree."""
    target_dir = target_dir.resolve()
    target_dir.mkdir(parents=True, exist_ok=True)

    # 1. Python
    py_dir = target_dir / "src" / "python_pkg"
    py_dir.mkdir(parents=True, exist_ok=True)
    (py_dir / "__init__.py").write_text('"""Synthetic Python Package."""\n__version__ = "1.0.0"\n', encoding="utf-8")
    (py_dir / "math_ops.py").write_text(f'''"""Mathematical utility module.

// IMPRINT: M1 {project_id} {author_id}
"""

from typing import Sequence, Union

Number = Union[int, float]


def safe_sum(values: Sequence[Number]) -> float:
    """Calculate the arithmetic sum of numbers safely."""
    total: float = 0.0
    for v in values:
        total += float(v)
    return total


def factorial(n: int) -> int:
    """Calculate factorial of non-negative integer."""
    if n < 0:
        raise ValueError("n must be non-negative")
    if n in (0, 1):
        return 1
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result
''', encoding="utf-8")

    (py_dir / "service.py").write_text('''"""Service layer implementation."""

class DataService:
    def __init__(self, endpoint: str) -> None:
        self.endpoint = endpoint
        self.cache: dict[str, str] = {}

    def fetch(self, key: str) -> str:
        if key not in self.cache:
            self.cache[key] = f"processed_{key}"
        return self.cache[key]
''', encoding="utf-8")

    # 2. C
    c_dir = target_dir / "src" / "native_c"
    c_dir.mkdir(parents=True, exist_ok=True)
    (c_dir / "fast_ops.h").write_text('''#ifndef FAST_OPS_H
#define FAST_OPS_H

#include <stddef.h>

typedef struct {
    int id;
    double weight;
} ItemRecord;

double compute_total_weight(const ItemRecord* items, size_t count);

#endif /* FAST_OPS_H */
''', encoding="utf-8")

    (c_dir / "fast_ops.c").write_text(f'''/*
 * fast_ops.c - High-performance numerical routines.
 *
 * IMPRINT: M1 {project_id} {author_id}
 */

#include "fast_ops.h"

double compute_total_weight(const ItemRecord* items, size_t count) {{
    double total = 0.0;
    size_t i;
    for (i = 0; i < count; i++) {{
        total += items[i].weight;
    }}
    return total;
}}
''', encoding="utf-8")

    # 3. C++
    cpp_dir = target_dir / "src" / "native_cpp"
    cpp_dir.mkdir(parents=True, exist_ok=True)
    (cpp_dir / "matrix.hpp").write_text('''#pragma once
#include <vector>
#include <stdexcept>

namespace math {

template <typename T>
class VectorBuffer {
public:
    explicit VectorBuffer(size_t capacity) : data_(capacity) {}
    void set(size_t index, T value) {
        if (index >= data_.size()) throw std::out_of_range("Index out of range");
        data_[index] = value;
    }
    T get(size_t index) const { return data_.at(index); }
    size_t size() const { return data_.size(); }
private:
    std::vector<T> data_;
};

} // namespace math
''', encoding="utf-8")

    (cpp_dir / "matrix.cpp").write_text(f'''// IMPRINT: M1 {project_id} {author_id}
#include "matrix.hpp"
#include <iostream>

void demonstrate_matrix() {{
    math::VectorBuffer<double> buf(10);
    buf.set(0, 3.14159);
}}
''', encoding="utf-8")

    # 4. JavaScript
    js_dir = target_dir / "src" / "frontend_js"
    js_dir.mkdir(parents=True, exist_ok=True)
    (js_dir / "client.js").write_text(f'''// IMPRINT: M1 {project_id} {author_id}
/**
 * API Client implementation in ES6.
 */
export class ApiClient {{
    constructor(baseUrl) {{
        this.baseUrl = baseUrl;
    }}

    async request(path, options = {{}}) {{
        const url = `${{this.baseUrl}}${{path}}`;
        return {{ status: 200, url }};
    }}
}}
''', encoding="utf-8")

    # 5. TypeScript
    ts_dir = target_dir / "src" / "frontend_ts"
    ts_dir.mkdir(parents=True, exist_ok=True)
    (ts_dir / "types.ts").write_text('''export interface UserConfig {
    username: string;
    role: "admin" | "member" | "guest";
    timeoutMs: number;
}

export type ResultCallback<T> = (err: Error | null, result?: T) => void;
''', encoding="utf-8")

    (ts_dir / "app.ts").write_text(f'''// IMPRINT: M1 {project_id} {author_id}
import {{ UserConfig }} from "./types";

export function initializeApp(cfg: UserConfig): boolean {{
    return cfg.username.length > 0 && cfg.timeoutMs > 0;
}}
''', encoding="utf-8")

    # 6. HTML
    html_dir = target_dir / "public"
    html_dir.mkdir(parents=True, exist_ok=True)
    (html_dir / "index.html").write_text(f'''<!DOCTYPE html>
<html lang="en">
<head>
    <!-- IMPRINT: M1 {project_id} {author_id} -->
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Synthetic Test Suite</title>
</head>
<body>
    <header>
        <h1>Polyglot Verification Lab</h1>
    </header>
    <main>
        <p>Validation test harness execution artifact.</p>
    </main>
</body>
</html>
''', encoding="utf-8")

    # 7. CSS
    (html_dir / "style.css").write_text(f'''/* IMPRINT: M1 {project_id} {author_id} */
:root {{
    --primary-color: #2563eb;
    --background: #f8fafc;
}}

body {{
    margin: 0;
    padding: 2rem;
    font-family: sans-serif;
    background-color: var(--background);
    color: #1e293b;
}}

header {{
    border-bottom: 2px solid var(--primary-color);
    margin-bottom: 1.5rem;
}}
''', encoding="utf-8")

    # 8. SQL
    sql_dir = target_dir / "db"
    sql_dir.mkdir(parents=True, exist_ok=True)
    (sql_dir / "schema.sql").write_text(f'''-- IMPRINT: M1 {project_id} {author_id}
-- Database initial schema setup

CREATE TABLE users (
    id VARCHAR(64) PRIMARY KEY,
    username VARCHAR(128) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_username ON users(username);

CREATE TABLE audit_log (
    log_id BIGSERIAL PRIMARY KEY,
    action VARCHAR(64) NOT NULL,
    user_id VARCHAR(64) REFERENCES users(id),
    timestamp TIMESTAMP WITH TIME ZONE NOT NULL
);
''', encoding="utf-8")

    # 9. Metadata & Docs
    (target_dir / "README.md").write_text(f'''# Synthetic Polyglot Validation Project

Created for the IMPRINT 0.2.0 automated validation laboratory.
Validates end-to-end multi-language discovery, imprinting, cryptographic signing,
and controlled attack verification.
''', encoding="utf-8")

    (target_dir / "LICENSE").write_text('''MIT License

Copyright (c) 2026 IMPRINT Project Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
''', encoding="utf-8")

    (target_dir / "package.json").write_text('''{
  "name": "synthetic-polyglot",
  "version": "1.0.0",
  "private": true,
  "description": "Validation test package"
}
''', encoding="utf-8")

    (target_dir / "config.yaml").write_text('''environment: testing
debug: false
workers: 4
timeout_seconds: 30
''', encoding="utf-8")

    (target_dir / "settings.toml").write_text('''[general]
app_name = "synthetic_polyglot"
version = "1.0.0"
features = ["diagnostics", "signing", "markers"]
''', encoding="utf-8")

    data_dir = target_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "records.csv").write_text('''id,name,value
1,alpha,42.5
2,beta,100.0
3,gamma,7.25
''', encoding="utf-8")

    # 10. Excluded files (policy excluded)
    git_dir = target_dir / ".git"
    git_dir.mkdir(parents=True, exist_ok=True)
    (git_dir / "config").write_text("[core]\nrepositoryformatversion = 0\n", encoding="utf-8")

    nm_dir = target_dir / "node_modules" / "dummy"
    nm_dir.mkdir(parents=True, exist_ok=True)
    (nm_dir / "index.js").write_text("module.exports = {};\n", encoding="utf-8")

    dist_dir = target_dir / "dist"
    dist_dir.mkdir(parents=True, exist_ok=True)
    (dist_dir / "bundle.js").write_text("console.log('bundled');\n", encoding="utf-8")

    # 11. Binary & Unsupported files
    assets_dir = target_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    # Minimal 1x1 PNG binary byte stream
    png_bytes = bytes([
        0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A,
        0x00, 0x00, 0x00, 0x0D, 0x49, 0x48, 0x44, 0x52,
        0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x01,
        0x08, 0x06, 0x00, 0x00, 0x00, 0x1F, 0x15, 0xC4,
        0x89, 0x00, 0x00, 0x00, 0x0A, 0x49, 0x44, 0x41,
        0x54, 0x78, 0x9C, 0x63, 0x00, 0x01, 0x00, 0x00,
        0x05, 0x00, 0x01, 0x0D, 0x0A, 0x2D, 0xB4, 0x00,
        0x00, 0x00, 0x00, 0x49, 0x45, 0x4E, 0x44, 0xAE,
        0x42, 0x60, 0x82,
    ])
    (assets_dir / "logo.png").write_bytes(png_bytes)

    # Unsupported language (Go)
    scripts_dir = target_dir / "scripts"
    scripts_dir.mkdir(parents=True, exist_ok=True)
    (scripts_dir / "helper.go").write_text('''package main

import "fmt"

func main() {
    fmt.Println("Helper script in Go")
}
''', encoding="utf-8")

    return target_dir
