export function FrozenPageRecovery({busy,shownPage,unavailableText='This page could not be loaded. Requested page unavailable.',onRetry}:{busy:boolean;shownPage?:number;unavailableText?:string;onRetry:()=>void}){
 return <div className="page-recovery"><p role="alert">{unavailableText} {shownPage?`Still showing page ${shownPage}. `:'No page has loaded. '}Retry reads the same frozen page; it does not load a newer snapshot.</p><button disabled={busy} onClick={onRetry}>Retry this page</button></div>;
}
