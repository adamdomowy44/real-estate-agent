export interface ToastItem {
  id: number;
  title: string;
  message: string;
  tone: 'success' | 'danger' | 'info';
}

class ToastStore {
  items = $state<ToastItem[]>([]);
  private nextId = 1;

  push(title: string, message: string, tone: ToastItem['tone'] = 'success'): void {
    const id = this.nextId++;
    this.items = [...this.items, { id, title, message, tone }];
    setTimeout(() => {
      this.dismiss(id);
    }, 4500);
  }

  dismiss(id: number): void {
    this.items = this.items.filter((item) => item.id !== id);
  }
}

export const toastStore = new ToastStore();
