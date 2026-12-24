import { useEffect } from 'react';

export default function Preview() {
  useEffect(() => {
    const script = document.createElement('script');
    script.src = '/cjn-widget.js';
    script.dataset.open = 'desktop';
    document.body.append(script);
    return () => script.remove();
  }, []);

  return null;
}
