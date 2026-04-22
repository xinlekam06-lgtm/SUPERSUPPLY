ocument.addEventListener('DOMContentLoaded', () => {
    const runAgentsBtn = document.getElementById('runAgentsBtn');
    const instructionInput = document.getElementById('instructionInput');
    const resultsSection = document.getElementById('resultsSection');
    
    // Agent Cards and Contents
    const agent1Card = document.getElementById('agent1Card');
    const agent2Card = document.getElementById('agent2Card');
    const agent3Card = document.getElementById('agent3Card');
    
    const agent1Content = document.getElementById('agent1Content');
    const agent2Content = document.getElementById('agent2Content');
    const agent3Content = document.getElementById('agent3Content');

    runAgentsBtn.addEventListener('click', async () => {
        const instruction = instructionInput.value.trim();
        if (!instruction) {
            alert('Please enter an instruction!');
            return;
        }

        // Reset UI
        resultsSection.style.display = 'flex';
        [agent1Card, agent2Card, agent3Card].forEach(card => {
            card.classList.remove('animate-in');
            card.style.opacity = '0';
        });

        // Set Loading state
        runAgentsBtn.disabled = true;
        runAgentsBtn.textContent = 'Processing...';

        agent1Card.classList.add('animate-in');
        agent1Content.innerHTML = '<span class="pulse">Extracting requirements...</span>';
        
        agent2Content.textContent = 'Waiting to start...';
        agent3Content.textContent = 'Waiting to start...';

        try {
            // Simulated API call (will be real soon)
            const response = await fetch('/api/run-agents', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ instruction })
            });
            
            const result = await response.json();
            
            if (response.ok) {
                // Agent 1 Display
                agent1Content.textContent = JSON.stringify(result.data.agent1_output, null, 2);
                
                // Agent 2 Display
                setTimeout(() => {
                    agent2Card.classList.add('animate-in');
                    agent2Content.innerHTML = '<span class="pulse">Finding optimal supplier...</span>';
                    
                    setTimeout(() => {
                        agent2Content.textContent = JSON.stringify(result.data.agent2_output, null, 2);
                        
                        // Agent 3 Display
                        setTimeout(() => {
                            agent3Card.classList.add('animate-in');
                            agent3Content.innerHTML = '<span class="pulse">Drafting email...</span>';
                            
                            setTimeout(() => {
                                agent3Content.textContent = result.data.agent3_output.email_body;
                                runAgentsBtn.disabled = false;
                                runAgentsBtn.textContent = 'Deploy Agents';
                            }, 1000);
                            
                        }, 500);
                        
                    }, 1000);
                    
                }, 500);

            } else {
                throw new Error(result.detail || 'An error occurred');
            }
            
        } catch (error) {
            agent1Content.textContent = 'Error: ' + error.message;
            runAgentsBtn.disabled = false;
            runAgentsBtn.textContent = 'Deploy Agents';
        }
    });
});
