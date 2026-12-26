<script>alert("script")</script>
<p onerror="alert(1)">Safe text</p>
<iframe src="https://bad.example">iframe contents</iframe>
<object data="https://bad.example">object contents</object>
<embed src="https://bad.example">
<form action="https://bad.example"><input type="text" value="raw control"></form>
<input type="checkbox" checked>
<style>body { background: url(https://bad.example); }</style>
<link rel="stylesheet" href="https://bad.example/style.css">
<a href="javascript:alert(1)">Unsafe link</a>
