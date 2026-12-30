import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface DocumentInfo {
  id: number;
  fileName: string;
  uploadedAt: string;
}

export interface Passage {
  text: string;
  score: number;
}

@Injectable({ providedIn: 'root' })
export class DocumentService {
  private http = inject(HttpClient);
  private api = 'http://localhost:8000/api';

  getDocuments(): Observable<DocumentInfo[]> {
    return this.http.get<DocumentInfo[]>(`${this.api}/documents`);
  }

  upload(file: File): Observable<{ id: number; fileName: string }> {
    const form = new FormData();
    form.append('file', file);
    return this.http.post<{ id: number; fileName: string }>(`${this.api}/documents`, form);
  }

  query(documentId: number, prompt: string): Observable<{ answers: Passage[] }> {
    return this.http.post<{ answers: Passage[] }>(`${this.api}/query`, { documentId, prompt });
  }
}