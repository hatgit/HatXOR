// Direct map controls run outside the studio and Verify job handlers.
async function mapProofJob(action) {
  const split = SH.KG;
  $('smsg').textContent = '';
  try {
    await action();
  } catch (error) {
    if (SH.KG !== split) return;
    SH.zk = null;
    SH.routesZk = null;
    window.reviewSplit?.('new');
    renderShares();
    $('smsg').textContent = SH.X !== SH.X0
      ? 'This copy cannot produce a proof. Restore X and try again.'
      : 'Could not build proof. ' + error.message;
  }
}
