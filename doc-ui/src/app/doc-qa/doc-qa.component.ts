import { Component, ElementRef, OnInit, ViewChild, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { DocumentInfo, DocumentService, Passage } from '../services/document.service';

type MessageType = 'info' | 'success' | 'error';

@Component({
  selector: 'app-doc-qa',
  imports: [FormsModule],
  templateUrl: './doc-qa.component.html',
  styleUrl: './doc-qa.component.css',
})
export class DocQaComponent implements OnInit {
  @ViewChild('fileInput') fileInput?: ElementRef<HTMLInputElement>;

  private docService = inject(DocumentService);

  documents = signal<DocumentInfo[]>([]);
  results = signal<Passage[]>([]);
  selectedId = signal<number | null>(null);
  selectedFile = signal<File | null>(null);
  prompt = signal('');
  loading = signal(false);
  message = signal('');
  messageType = signal<MessageType>('info');

  ngOnInit(): void {
    this.loadDocuments();
  }

  loadDocuments(): void {
    this.docService.getDocuments().subscribe({
      next: (docs) => this.documents.set(docs),
      error: () => this.showMessage('Could not reach the backend. Is uvicorn running?', 'error'),
    });
  }

  onFileSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    this.selectedFile.set(input.files?.[0] ?? null);
  }

  upload(): void {
    const file = this.selectedFile();
    if (!file || this.loading()) return;

    this.loading.set(true);
    this.showMessage('');

    this.docService.upload(file).subscribe({
      next: (res) => {
        this.showMessage(`Uploaded ${res.fileName}`, 'success');
        this.selectedId.set(res.id);
        this.selectedFile.set(null);
        if (this.fileInput) this.fileInput.nativeElement.value = '';
        this.loading.set(false);
        this.loadDocuments();
      },
      error: (err) => {
        this.showMessage(err.error?.detail ?? 'Upload failed.', 'error');
        this.loading.set(false);
      },
    });
  }

  ask(): void {
    const id = this.selectedId();
    const question = this.prompt().trim();
    if (id === null || !question || this.loading()) return;

    this.loading.set(true);
    this.showMessage('');

    this.docService.query(id, question).subscribe({
      next: (res) => {
        this.results.set(res.answers);
        if (!res.answers.length) {
          this.showMessage('No matching text found. Try different words.', 'info');
        }
        this.loading.set(false);
      },
      error: (err) => {
        this.showMessage(err.error?.detail ?? 'Search failed.', 'error');
        this.loading.set(false);
      },
    });
  }

  formatSize(bytes: number): string {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  }

  private showMessage(text: string, type: MessageType = 'info'): void {
    this.message.set(text);
    this.messageType.set(type);
  }
}
/* import { Component, inject, signal, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { DocumentService, DocumentInfo, Passage } from '../services/document.service';

@Component({
  selector: 'app-doc-qa',
  imports: [FormsModule],
  template: `
    <div class="container">
      <h1>Document Q&amp;A</h1>

      <section>
        <h2>1. Upload a file (.txt, .md, .pdf)</h2>
        <input type="file" accept=".txt,.md,.pdf,.docx" (change)="onFileSelected($event)" />
        <button (click)="upload()" [disabled]="!file || loading()">Upload</button>
      </section>

      <section>
        <h2>2. Choose a document</h2>
        <select [(ngModel)]="selectedId">
          <option [ngValue]="null">-- select a document --</option>
          @for (doc of documents(); track doc.id) {
            <option [ngValue]="doc.id">{{ doc.fileName }}</option>
          }
        </select>
      </section>

      <section>
        <h2>3. Ask a question</h2>
        <textarea rows="3" [(ngModel)]="prompt" placeholder="e.g. What does the report say about revenue?"></textarea>
        <button (click)="ask()" [disabled]="!selectedId() || !prompt.trim() || loading()">Search</button>
      </section>

      @if (loading()) {
        <p class="status">Working...</p>
      }
      @if (message()) {
        <p class="status">{{ message() }}</p>
      }

      @if (results().length) {
        <section>
          <h2>Relevant passages</h2>
          @for (p of results(); track $index) {
            <div class="passage">
              <div class="score">Match score: {{ p.score }}</div>
              <p>{{ p.text }}</p>
            </div>
          }
        </section>
      }
    </div>
  `,
  styles: [`
    .container { max-width: 800px; margin: 40px auto; font-family: Arial, sans-serif; }
    section { margin-bottom: 24px; }
    textarea, select { display: block; width: 100%; margin: 8px 0; padding: 8px; }
    button { padding: 8px 16px; cursor: pointer; }
    button:disabled { opacity: 0.5; cursor: not-allowed; }
    .status { color: #555; font-style: italic; }
    .passage { border-left: 4px solid #3f51b5; background: #f5f6fa; padding: 12px; margin: 12px 0; }
    .score { font-size: 12px; color: #666; }
  `],
})
export class DocQaComponent implements OnInit {
  private docService = inject(DocumentService);

  documents = signal<DocumentInfo[]>([]);
  results = signal<Passage[]>([]);
  selectedId = signal<number | null>(null);
  loading = signal(false);
  message = signal('');

  file: File | null = null;
  prompt = '';

  ngOnInit(): void {
    this.loadDocuments();
  }

  loadDocuments(): void {
    this.docService.getDocuments().subscribe({
      next: (docs) => this.documents.set(docs),
      error: () => this.message.set('Could not reach the backend. Is uvicorn running?'),
    });
  }

  onFileSelected(event: Event): void {
    this.file = (event.target as HTMLInputElement).files?.[0] ?? null;
  }

  upload(): void {
    if (!this.file) return;
    this.loading.set(true);
    this.message.set('');

    this.docService.upload(this.file).subscribe({
      next: (res) => {
        this.message.set(`Uploaded ${res.fileName}`);
        this.selectedId.set(res.id);
        this.loading.set(false);
        this.loadDocuments();
      },
      error: (err) => {
        this.message.set(err.error?.detail ?? 'Upload failed.');
        this.loading.set(false);
      },
    });
  }

  ask(): void {
    const id = this.selectedId();
    if (id === null) return;
    this.loading.set(true);
    this.message.set('');

    this.docService.query(id, this.prompt).subscribe({
      next: (res) => {
        this.results.set(res.answers);
        if (!res.answers.length) this.message.set('No matching text found. Try different words.');
        this.loading.set(false);
      },
      error: (err) => {
        this.message.set(err.error?.detail ?? 'Search failed.');
        this.loading.set(false);
      },
    });
  }
} */