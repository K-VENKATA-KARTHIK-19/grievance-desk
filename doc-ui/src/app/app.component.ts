import { Component } from '@angular/core';
import { DocQaComponent } from './doc-qa/doc-qa.component';
@Component({
  selector: 'app-root',
  imports: [DocQaComponent],
  templateUrl: './app.component.html',
  styleUrl: './app.component.css'
})
export class AppComponent {
  title = 'doc-ui';
}
