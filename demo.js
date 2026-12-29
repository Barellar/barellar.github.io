// Simulates the API in labs/object-authorization. Nothing is sent anywhere.
{
  const user = 'Amara';
  const accounts = {
    1001: { owner: 'Amara', balance: '₦184,500' },
    1002: { owner: 'Tunde', balance: '₦2,340,000' },
    1003: { owner: 'Zainab', balance: '₦67,250' },
  };
  const demo = document.querySelector('.demo');
  const put = (name, text) => { demo.querySelector(`[data-${name}]`).textContent = text; };

  const update = () => {
    const id = demo.querySelector('[name=account]:checked').value;
    const checks = demo.querySelector('[name=server]:checked').value === 'fixed';
    const { owner, balance } = accounts[id];
    const own = owner === user;
    const state = own ? 'own' : checks ? 'blocked' : 'leak';

    demo.dataset.state = state;
    put('path', `/accounts/${id}`);
    put('status', state === 'blocked' ? '404 Not Found' : '200 OK');
    put('owner', state === 'blocked' ? 'Nothing returned' : `${owner}'s account`);
    put('balance', state === 'blocked' ? 'No data' : balance);
    put('verdict', {
      own: 'Correct. Amara asked for her own account and got it.',
      leak: `Data leak. Amara is signed in, but the server never checked that account ${id} is hers.`,
      blocked: `Blocked. The server checked who owns account ${id} before answering.`,
    }[state]);
  };

  demo.addEventListener('change', update);
  update(); // browsers may restore earlier choices on reload
}
